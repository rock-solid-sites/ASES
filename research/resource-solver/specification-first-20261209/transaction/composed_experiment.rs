// Test-only extension of the existing Store; not a release API.
use super::*;
use std::collections::BTreeMap;
const GENERATED:&str=include_str!("composed-generated.sql");
const DIRECT:&str="SELECT case_id, CASE WHEN COUNT(*)>0 AND
 SUM(CASE WHEN owner=expected_owner AND payer=expected_payer AND caller IS 1
 AND project IS 1 AND route IS 1 AND funding IS 1 AND price_known IS 1
 AND observed_at<=:now AND :now<observed_at+ttl AND unit=expected_unit
 AND balance>=amount AND amount>0 THEN 0 ELSE 1 END)=0
 THEN 1 ELSE 0 END FROM claims GROUP BY case_id ORDER BY case_id";

pub(super) fn init(s:&Store)->Result<()>{
 s.db.execute_batch("
 CREATE TABLE IF NOT EXISTS exp_context(job TEXT PRIMARY KEY,principal TEXT NOT NULL,project TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS exp_binding(job TEXT,meter TEXT,owner TEXT,payer TEXT,provider TEXT,product TEXT,period TEXT,unit TEXT,route TEXT,PRIMARY KEY(job,meter));
 CREATE TABLE IF NOT EXISTS exp_caller(principal TEXT,project TEXT,account TEXT,PRIMARY KEY(principal,project,account));
 CREATE TABLE IF NOT EXISTS exp_route(principal TEXT,project TEXT,meter TEXT,route TEXT,PRIMARY KEY(principal,project,meter,route));
 CREATE TABLE IF NOT EXISTS exp_funding(principal TEXT,project TEXT,meter TEXT,payer TEXT,route TEXT,kind TEXT,PRIMARY KEY(principal,project,meter,payer,route,kind));
 ")?; Ok(())
}
pub(super) fn applies(tx:&Transaction<'_>,job:&str)->Result<bool>{
 Ok(tx.query_row("SELECT EXISTS(SELECT 1 FROM exp_context WHERE job=?1)",[job],|r|r.get(0))?)
}
const SOURCE:&str=r#"
WITH claims AS (
 SELECT 1 AS case_id,json_extract(m.data,'$.account') AS owner,b.owner AS expected_owner,
 json_extract(a.data,'$.payer_ref') AS payer,b.payer AS expected_payer,
 EXISTS(SELECT 1 FROM exp_caller c WHERE c.principal=x.principal AND c.project=x.project
 AND c.account=json_extract(m.data,'$.account')) AS caller,
 CASE WHEN json_extract(a.data,'$.registration_status')='verified'
 AND json_extract(a.data,'$.credential_status')='working'
 AND json_extract(a.data,'$.entitlement_status')='active'
 AND json_extract(a.data,'$.provider')=json_extract(m.data,'$.provider')
 AND json_extract(a.data,'$.observed_at')<=:now
 AND :now<json_extract(a.data,'$.observed_at')+json_extract(a.data,'$.ttl_seconds')
 AND EXISTS(SELECT 1 FROM json_each(a.data,'$.allowed_projects') WHERE value=x.project)
 THEN 1 ELSE 0 END AS project,
 CASE WHEN b.provider=json_extract(m.data,'$.provider') AND b.product=json_extract(m.data,'$.product')
 AND b.period=json_extract(m.data,'$.period')
 AND EXISTS(SELECT 1 FROM exp_route r WHERE r.principal=x.principal AND r.project=x.project
 AND r.meter=b.meter AND r.route=b.route) THEN 1 ELSE 0 END AS route,
 EXISTS(SELECT 1 FROM exp_funding f WHERE f.principal=x.principal AND f.project=x.project
 AND f.meter=b.meter AND f.payer=json_extract(a.data,'$.payer_ref') AND f.route=b.route AND f.kind='free-only') AS funding,
 CASE WHEN json_extract(m.data,'$.chargeable')=0 AND json_extract(m.data,'$.price_per_unit_micros')=0
 AND json_type(m.data,'$.price_currency')='null' THEN 1 ELSE 0 END AS price_known,
 json_extract(m.data,'$.observed_at') AS observed_at,json_extract(m.data,'$.ttl_seconds') AS ttl,
 json_extract(m.data,'$.unit') AS unit,b.unit AS expected_unit,
 (SELECT value FROM json_each(:balances) WHERE key=json_extract(c.value,'$.meter_id')) AS balance,
 json_extract(c.value,'$.amount') AS amount
 FROM json_each(:proposal,'$.claims') c
 JOIN exp_context x ON x.job=json_extract(:proposal,'$.job_id') AND x.project=json_extract(:proposal,'$.project_id')
 LEFT JOIN meters m ON m.id=json_extract(c.value,'$.meter_id')
 LEFT JOIN accounts a ON a.id=json_extract(m.data,'$.account')
 LEFT JOIN exp_binding b ON b.job=x.job AND b.meter=json_extract(c.value,'$.meter_id')
)
"#;
fn query(tx:&Transaction<'_>,p:&Proposal,at:i64,balances:&BTreeMap<String,i64>,sql:&str)->Result<bool>{
 let proposal=serde_json::to_string(p)?;let balances=serde_json::to_string(balances)?;
 let args=rusqlite::named_params!{":proposal": &proposal,":balances": &balances,":now":at};
 let n:i64=tx.query_row(&format!("{SOURCE} SELECT COUNT(*) FROM claims"),args,|r|r.get(0))?;
 if n!=p.claims.len() as i64 || n==0{return Ok(false);}
 let eligible:Option<i64>=tx.query_row(&format!("{SOURCE} {sql}"),args,|r|r.get(1)).optional()?;
 Ok(eligible==Some(1))
}
fn decisions(tx:&Transaction<'_>,p:&Proposal,at:i64,held:bool)->Result<(bool,bool)>{
 p.verify()?;
 if p.claims.is_empty() || p.paid_spend_cap_micros.is_some() || p.paid_spend_cap_currency.is_some(){return Ok((false,false));}
 let raw:Option<String>=tx.query_row("SELECT data FROM accounts WHERE id=?1",[&p.account_id],|r|r.get(0)).optional()?;
 let Some(raw)=raw else{return Ok((false,false));};
 let a:catalog::Account=serde_json::from_str(&raw)?;
 let env=Store::env(tx,&p.environment_id)?;
 if a.registration_status!="verified" || a.credential_status!="working" || a.entitlement_status!="active"
 || !a.fresh(at) || !a.allowed_projects.contains(&p.project_id) || env.account!=p.account_id || env.provider!=a.provider || !env.fresh(at){return Ok((false,false));}
 let scope:i64=tx.query_row("SELECT EXISTS(SELECT 1 FROM exp_context x JOIN exp_caller c
 ON x.principal=c.principal AND x.project=c.project WHERE x.job=?1 AND x.project=?2 AND c.account=?3)",
 params![p.job_id,p.project_id,p.account_id],|r|r.get(0))?;
 if scope!=1{return Ok((false,false));}
 if !held{
  let slots:i64=tx.query_row("SELECT COUNT(*) FROM jobs WHERE env=?1 AND state IN ('RESERVED','AUTHORIZED','LAUNCHING','RUNNING')",[&p.environment_id],|r|r.get(0))?;
  if slots>=i64::from(env.max_parallel){return Ok((false,false));}
 }else{
  let n:i64=tx.query_row("SELECT COUNT(*) FROM claims WHERE job_id=?1",[&p.job_id],|r|r.get(0))?;
  let usage:i64=tx.query_row("SELECT COUNT(*) FROM usage_events WHERE job_id=?1",[&p.job_id],|r|r.get(0))?;
  if n!=p.claims.len() as i64 || usage!=0{return Ok((false,false));}
 }
 let mut balances=BTreeMap::new();
 for c in &p.claims{
  let m=Store::meter(tx,&c.meter_id)?;
  if m.observed_at.checked_add(m.ttl_seconds).is_none() || !m.covers_forecast(at,p.estimated_wall_seconds){return Ok((false,false));}
  let raw:Option<String>=tx.query_row("SELECT data FROM accounts WHERE id=?1",[&m.account],|r|r.get(0)).optional()?;
  if let Some(raw)=raw{
   let a:catalog::Account=serde_json::from_str(&raw)?;
   if a.observed_at.checked_add(a.ttl_seconds).is_none(){return Ok((false,false));}
  }
  let mut available=Store::balance(tx,&c.meter_id,at)?.available;
  if held{
   let owned:Option<i64>=tx.query_row("SELECT amount FROM claims WHERE job_id=?1 AND meter_id=?2",params![p.job_id,c.meter_id],|r|r.get(0)).optional()?;
   let requested=as_i64(c.amount,"claim")?;
   if owned!=Some(requested){return Ok((false,false));}
   available=checked_add(available,requested,"own reservation")?;
  }
  balances.insert(c.meter_id.clone(),available);
 }
 Ok((query(tx,p,at,&balances,GENERATED)?,query(tx,p,at,&balances,DIRECT)?))
}
pub(super) fn validate(tx:&Transaction<'_>,p:&Proposal,at:i64,held:bool)->Result<i64>{
 let (generated,direct)=decisions(tx,p,at,held)?;
 if generated!=direct{return Err(Error::Conflict("generated/direct predicate discrepancy".into()));}
 if !generated{return Err(Error::Invalid("synthetic composed qualification refused".into()));}
 Ok(0)
}
#[cfg(test)]
mod tests{
 use super::*;
 use std::path::PathBuf;
 use std::sync::{Arc,Barrier};
 const T:i64=1_800_000_000;
 fn account(id:&str,provider:&str)->catalog::Account{
  catalog::Account{id:id.into(),provider:provider.into(),payer_ref:format!("payer-{id}"),registration_status:"verified".into(),
   credential_status:"working".into(),entitlement_status:"active".into(),allowed_projects:vec!["project".into()],
   source:"synthetic".into(),observed_at:T,ttl_seconds:2000}
 }
 fn setup()->(tempfile::TempDir,PathBuf,Store,Proposal){
  let d=tempfile::tempdir().unwrap();let path=d.path().join("ledger.sqlite");let mut s=Store::open(&path).unwrap();
  for (id,provider,meter,unit,limit) in [("a","github","core","core-minute",100),("b","grove","model","symbolic-request",50),("c","storage","disk","byte-minute",1000)]{
   s.register_account(&account(id,provider)).unwrap();
   s.register_meter(&Meter{id:meter.into(),account:id.into(),provider:provider.into(),product:"fixture".into(),
    period:"period".into(),unit:unit.into(),limit,guard:0,observed_at:T,ttl_seconds:2000,source:"synthetic".into(),
    period_start:None,period_end:None,price_per_unit_micros:0,price_currency:None,chargeable:false}).unwrap();
   s.db.execute("INSERT INTO exp_caller VALUES ('principal','project',?1)",[id]).unwrap();
   s.db.execute("INSERT INTO exp_route VALUES ('principal','project',?1,'route')",[meter]).unwrap();
   s.db.execute("INSERT INTO exp_funding VALUES ('principal','project',?1,?2,'route','free-only')",params![meter,format!("payer-{id}")]).unwrap();
  }
  s.register_environment(&Environment{id:"env".into(),account:"a".into(),provider:"github".into(),max_parallel:3,
   observed_at:T,ttl_seconds:2000,source:"synthetic".into()}).unwrap();
  let p=Proposal{job_id:"j".into(),account_id:"a".into(),project_id:"project".into(),environment_id:"env".into(),estimated_wall_seconds:60,
   claims:vec![Claim{meter_id:"core".into(),amount:40},Claim{meter_id:"model".into(),amount:20},Claim{meter_id:"disk".into(),amount:100}],
   paid_spend_cap_micros:None,paid_spend_cap_currency:None,forecast_context:None};
  (d,path,s,p)
 }
 fn bind(s:&mut Store,job:&str){
  s.db.execute("INSERT INTO exp_context VALUES (?1,'principal','project')",[job]).unwrap();
  for (meter,owner,provider,unit) in [("core","a","github","core-minute"),("model","b","grove","symbolic-request"),("disk","c","storage","byte-minute")]{
   s.db.execute("INSERT INTO exp_binding VALUES (?1,?2,?3,?4,?5,'fixture','period',?6,'route')",params![job,meter,owner,format!("payer-{owner}"),provider,unit]).unwrap();
  }
 }
 fn balances(s:&mut Store)->Vec<i64>{
  let map:BTreeMap<_,_>=s.balances(T).unwrap().into_iter().map(|b|(b.meter_id,b.available)).collect();
  ["core","model","disk"].iter().map(|k|map[*k]).collect()
 }
 fn revision(s:&Store)->i64{s.catalog_version().unwrap()}
 fn reserve(s:&mut Store,p:&Proposal)->Reservation{s.reserve(p,revision(s),T).unwrap()}
 fn assert_decisions(s:&mut Store,p:&Proposal,at:i64,expected:bool){
  let tx=s.db.transaction_with_behavior(TransactionBehavior::Immediate).unwrap();
  assert_eq!(decisions(&tx,p,at,false).unwrap(),(expected,expected));
 }
 fn rejected(s:&mut Store,p:&Proposal,at:i64){
  let before=balances(s);assert_decisions(s,p,at,false);
  assert!(!s.quote(p,at).unwrap().eligible);
  assert!(s.reserve(p,revision(s),at).is_err());
  assert!(s.job(&p.job_id).is_err());
  assert!(s.event_log(Some(&p.job_id)).unwrap().is_empty());
  assert_eq!(balances(s),before);
 }
 #[test] fn composed_reservation_replay_and_reopen(){
  let (_d,path,mut s,p)=setup();
  assert!(s.reserve(&p,revision(&s),T).is_err(),"ordinary mixed account guard changed");
  bind(&mut s,"j");assert_decisions(&mut s,&p,T,true);assert!(s.quote(&p,T).unwrap().eligible);
  assert!(!reserve(&mut s,&p).replayed);
  assert_eq!(balances(&mut s),vec![60,30,900]);
  assert_eq!(s.job("j").unwrap()["meters"].as_array().unwrap().len(),3);
  assert!(reserve(&mut s,&p).replayed);assert_eq!(balances(&mut s),vec![60,30,900]);
  drop(s);let mut s=Store::open(&path).unwrap();
  assert_eq!(s.job("j").unwrap()["state"],"RESERVED");assert_eq!(balances(&mut s),vec![60,30,900]);
  assert!(reserve(&mut s,&p).replayed);
 }
 #[test] fn composed_missing_caller(){
  let (_d,_path,mut s,p)=setup();bind(&mut s,"j");
  s.db.execute("DELETE FROM exp_caller WHERE account='b'",[]).unwrap();rejected(&mut s,&p,T);
 }
 #[test] fn composed_source_join_denials(){
  for sql in [
   "DELETE FROM exp_binding WHERE meter='model'",
   "UPDATE exp_binding SET payer='wrong' WHERE meter='model'",
   "UPDATE exp_binding SET owner='wrong' WHERE meter='model'",
   "UPDATE exp_binding SET unit='wrong' WHERE meter='model'",
   "UPDATE exp_binding SET period='wrong' WHERE meter='model'",
   "UPDATE exp_binding SET provider='wrong' WHERE meter='model'",
   "DELETE FROM exp_route WHERE meter='model'",
   "DELETE FROM exp_funding WHERE meter='model'",
   "UPDATE exp_funding SET kind='paid' WHERE meter='model'",
   "UPDATE accounts SET data=json_set(data,'$.allowed_projects',json('[]')) WHERE id='b'",
   "UPDATE accounts SET data=json_set(data,'$.entitlement_status','unknown') WHERE id='b'",
   "UPDATE accounts SET data=json_set(data,'$.ttl_seconds',0) WHERE id='b'",
   "DELETE FROM accounts WHERE id='b'",
   "UPDATE meters SET data=json_set(data,'$.chargeable',json('true'),'$.price_per_unit_micros',1,'$.price_currency','USD') WHERE id='model'",
   "UPDATE meters SET data=json_set(data,'$.observed_at',1800000001) WHERE id='model'",
  ]{
   let (_d,_path,mut s,p)=setup();bind(&mut s,"j");s.db.execute(sql,[]).unwrap();rejected(&mut s,&p,T);
  }
 }
 #[test] fn composed_exact_expiry(){
  let (_d,_path,mut s,p)=setup();bind(&mut s,"j");
  s.db.execute("UPDATE meters SET data=json_set(data,'$.ttl_seconds',10) WHERE id='model'",[]).unwrap();
  assert_decisions(&mut s,&p,T+9,true);rejected(&mut s,&p,T+10);
 }
 #[test] fn composed_capacity_and_competition(){
  let (_d,path,mut s,mut p)=setup();bind(&mut s,"j");bind(&mut s,"k");
  p.claims[2].amount=1001;rejected(&mut s,&p,T);
  p.claims[2].amount=1000;assert_decisions(&mut s,&p,T,true);
  p.claims[2].amount=100;p.claims[1].amount=30;
  let mut q=p.clone();q.job_id="k".into();let rev=revision(&s);let barrier=Arc::new(Barrier::new(2));
  let handles:Vec<_>=[p,q].into_iter().map(|p|{
   let path=path.clone();let b=barrier.clone();
   std::thread::spawn(move||{let mut s=Store::open(path).unwrap();b.wait();s.reserve(&p,rev,T).is_ok()})
  }).collect();
  assert_eq!(handles.into_iter().map(|h|h.join().unwrap()).filter(|x|*x).count(),1);
  assert_eq!(balances(&mut s),vec![60,20,900]);
 }
 #[test] fn composed_launch_revalidation(){
  for change in ["debit","stale","grant"]{
   let (_d,_path,mut s,p)=setup();bind(&mut s,"j");
   if change=="stale"{s.db.execute("UPDATE meters SET data=json_set(data,'$.ttl_seconds',10) WHERE id='model'",[]).unwrap();}
   reserve(&mut s,&p);let rev=revision(&s);s.acknowledge("j","ack",rev,T).unwrap();
   if change=="debit"{s.provider_report("outside","model",31,None,T+1,"synthetic").unwrap();}
   if change=="grant"{
    let tx=s.db.transaction_with_behavior(TransactionBehavior::Immediate).unwrap();
    tx.execute("DELETE FROM exp_caller WHERE account='b'",[]).unwrap();Store::bump_catalog(&tx).unwrap();tx.commit().unwrap();
   }
   let before=s.job("j").unwrap();let events=s.event_log(Some("j")).unwrap();let headroom=balances(&mut s);
   assert!(s.launch_mock("j","launch",T+10).is_err());
   assert_eq!(s.job("j").unwrap(),before);assert_eq!(s.event_log(Some("j")).unwrap(),events);assert_eq!(balances(&mut s),headroom);
   s.finalize("j","cancelled",T+11).unwrap();
   assert_eq!(balances(&mut s),if change=="debit"{vec![100,19,1000]}else{vec![100,50,1000]});
  }
 }
 #[test] fn composed_mock_only_and_receipt_guard(){
  let (_d,_path,mut s,p)=setup();bind(&mut s,"j");
  reserve(&mut s,&p);let rev=revision(&s);s.acknowledge("j","ack",rev,T).unwrap();
  assert!(s.begin_launch("j","native",rev,T+1).is_err());assert_eq!(s.job("j").unwrap()["state"],"AUTHORIZED");
  assert_eq!(s.launch_mock("j","mock",T+1).unwrap(),"MOCK_RUNNING");
  assert_eq!(s.launch_mock("j","mock",T+2).unwrap(),"RUNNING_REPLAY");
  assert!(s.observe_usage("unbound",Some("j"),"model",5,T+2,"synthetic").is_err());
  assert_eq!(s.observe_usage("external",None,"model",5,T+2,"synthetic").unwrap(),"USAGE_RECORDED");
  assert_eq!(s.observe_usage("external",None,"model",5,T+2,"synthetic").unwrap(),"USAGE_REPLAY");
  s.finalize("j","completed",T+3).unwrap();assert_eq!(balances(&mut s),vec![100,45,1000]);
 }
}
