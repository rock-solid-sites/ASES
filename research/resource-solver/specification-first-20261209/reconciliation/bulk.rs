// Test-only projection over the existing resource-control ledger.
use super::*;
use std::time::Instant;

const BULK:&str=r#"
WITH ranked AS (
 SELECT meter_id,used,complete_through,
 ROW_NUMBER() OVER(PARTITION BY meter_id ORDER BY observed_at DESC,rowid DESC) AS rank
 FROM provider_reports
), latest AS (
 SELECT meter_id,used,complete_through FROM ranked WHERE rank=1
), by_job AS (
 SELECT meter_id,job_id,SUM(amount) AS used FROM usage_events GROUP BY meter_id,job_id
), local AS (
 SELECT meter_id,SUM(used) AS used FROM by_job GROUP BY meter_id
), recent AS (
 SELECT u.meter_id,SUM(u.amount) AS used FROM usage_events u JOIN latest l ON l.meter_id=u.meter_id
 WHERE u.occurred_at>l.complete_through GROUP BY u.meter_id
), reserved AS (
 SELECT c.meter_id,SUM(MAX(c.amount-COALESCE(u.used,0),0)) AS amount
 FROM claims c JOIN jobs j ON j.id=c.job_id
 LEFT JOIN by_job u ON u.meter_id=c.meter_id AND u.job_id=c.job_id
 WHERE j.state NOT IN ('CLOSED','EXPIRED') GROUP BY c.meter_id
)
SELECT m.id,m.data,COALESCE(local.used,0),latest.used,latest.complete_through,
 COALESCE(recent.used,0),COALESCE(reserved.amount,0)
 FROM meters m LEFT JOIN local ON local.meter_id=m.id
 LEFT JOIN latest ON latest.meter_id=m.id LEFT JOIN recent ON recent.meter_id=m.id
 LEFT JOIN reserved ON reserved.meter_id=m.id ORDER BY m.id
"#;

fn bulk(s:&mut Store,at:i64,sql:&str)->Result<Vec<Balance>>{
 let tx=s.db.transaction_with_behavior(TransactionBehavior::Deferred)?;
 let result={
  let mut stmt=tx.prepare(sql)?;
  let mut rows=stmt.query([])?;
  let mut out=Vec::new();
  while let Some(r)=rows.next()?{
   let id:String=r.get(0)?;
   let m:Meter=serde_json::from_str(&r.get::<_,String>(1)?)?;
   let local:i64=r.get(2)?;
   let provider:Option<i64>=r.get(3)?;
   let watermark:Option<i64>=r.get(4)?;
   let recent:i64=r.get(5)?;
   let reserved:i64=r.get(6)?;
   out.push(Store::balance_from_totals(m,&id,at,local,provider,watermark,recent,reserved)?);
  }
  out
 };
 tx.commit()?;Ok(result)
}
const T:i64=1_800_000_000;
fn fixture(meters:usize,jobs:usize)->(tempfile::TempDir,Store){
 let d=tempfile::tempdir().unwrap();let mut s=Store::open(d.path().join("ledger.sqlite")).unwrap();
 s.register_account(&catalog::Account{id:"a".into(),provider:"github".into(),payer_ref:"payer-a".into(),
 registration_status:"verified".into(),credential_status:"working".into(),entitlement_status:"active".into(),
 allowed_projects:vec!["p".into()],source:"synthetic".into(),observed_at:T,ttl_seconds:1000}).unwrap();
 s.register_environment(&Environment{id:"env".into(),account:"a".into(),provider:"github".into(),
 max_parallel:100000,observed_at:T,ttl_seconds:1000,source:"synthetic".into()}).unwrap();
 for i in 0..meters{
  s.register_meter(&Meter{id:format!("m{i:04}"),account:"a".into(),provider:"github".into(),product:"fixture".into(),
  period:"period".into(),unit:"core-minute".into(),limit:1000000,guard:10,observed_at:T,ttl_seconds:1000,
  source:"synthetic".into(),period_start:None,period_end:None,price_per_unit_micros:0,price_currency:None,chargeable:false}).unwrap();
 }
 let tx=s.db.transaction_with_behavior(TransactionBehavior::Immediate).unwrap();
 for i in 0..meters{
  let meter=format!("m{i:04}");
  for j in 0..jobs{
   let job=format!("j{i:04}-{j:04}");
   let state=match j%4{0=>"RUNNING",1=>"RESERVED",2=>"CLOSED",_=>"EXPIRED"};
   let p=Proposal{job_id:job.clone(),account_id:"a".into(),project_id:"p".into(),environment_id:"env".into(),
    estimated_wall_seconds:60,claims:vec![Claim{meter_id:meter.clone(),amount:20}],paid_spend_cap_micros:None,
    paid_spend_cap_currency:None,forecast_context:None};
   tx.execute("INSERT INTO jobs(id,env,proposal,catalog_version,state,expires_at,created_at) VALUES (?1,'env',?2,0,?3,?4,?5)",
    params![job,serde_json::to_string(&p).unwrap(),state,T+900,T]).unwrap();
   tx.execute("INSERT INTO claims VALUES (?1,?2,20)",params![job,meter]).unwrap();
   if state!="RESERVED" && state!="EXPIRED"{
    for k in 0..2{
     tx.execute("INSERT INTO usage_events VALUES (?1,?2,?3,?4,?5,'synthetic')",
      params![format!("u{i}-{j}-{k}"),job,meter,if j%8==0{13}else{4},T+10+k]).unwrap();
    }
   }
  }
  if jobs>0{
   tx.execute("INSERT INTO usage_events VALUES (?1,NULL,?2,3,?3,'synthetic')",params![format!("external-{i}"),meter,T+12]).unwrap();
   if i%3!=0{
    tx.execute("INSERT INTO provider_reports VALUES (?1,?2,?3,?4,?5,'synthetic')",
     params![format!("pr-{i}"),meter,(jobs*8) as i64,if i%3==1{Some(T+10)}else{None},T+13]).unwrap();
   }
  }
 }
 tx.commit().unwrap();(d,s)
}
fn compare(s:&mut Store,at:i64,sql:&str)->Vec<Balance>{
 let a=s.balances(at).unwrap();let b=bulk(s,at,sql).unwrap();
 assert_eq!(serde_json::to_value(&a).unwrap(),serde_json::to_value(&b).unwrap(),"complete balance vector");
 b
}
fn insert_usage(s:&Store,id:&str,job:Option<&str>,meter:&str,n:i64,t:i64){
 s.db.execute("INSERT INTO usage_events VALUES (?1,?2,?3,?4,?5,'synthetic')",params![id,job,meter,n,t]).unwrap();
}
fn report(s:&Store,id:&str,meter:&str,n:i64,through:Option<i64>,t:i64){
 s.db.execute("INSERT INTO provider_reports VALUES (?1,?2,?3,?4,?5,'synthetic')",params![id,meter,n,through,t]).unwrap();
}
fn watermark(sql:&str){
 let (_d,mut s)=fixture(3,0);
 insert_usage(&s,"before",None,"m0000",5,T+1);
 insert_usage(&s,"equal",None,"m0000",10,T+2);
 insert_usage(&s,"after",None,"m0000",3,T+3);
 report(&s,"old","m0000",20,Some(T+2),T+4);
 report(&s,"latest","m0000",25,Some(T+2),T+4);
 insert_usage(&s,"covered",None,"m0001",100,T+1);
 report(&s,"small","m0001",5,Some(T+2),T+4);
 let b=compare(&mut s,T+5,sql);
 assert_eq!((b[0].local_observed,b[0].provider_reported,b[0].effective_consumed,b[0].available),(18,Some(25),28,999962));
 assert_eq!(b[1].effective_consumed,100);
 assert_eq!((b[2].local_observed,b[2].provider_reported,b[2].available),(0,None,999990));
}
fn active(sql:&str){
 let (_d,mut s)=fixture(3,4);
 // j0 running consumed 26 > 20; j1 reserved 20; j2 closed used 8; j3 expired 0; external 3.
 let b=compare(&mut s,T+1000,sql);
 assert_eq!((b[0].local_observed,b[0].active_reserved_remaining,b[0].available,b[0].fresh),(37,20,999933,false));
 assert_eq!(b[2].effective_consumed,69); // unknown coverage 32 + 37
 assert_eq!(b[2].provider_complete_through,None);
}
#[test] fn bulk_watermark(){watermark(BULK)}
#[test] fn bulk_active(){active(BULK)}
#[test] #[ignore] fn bulk_mutant_watermark(){let q=BULK.replace("u.occurred_at>l.complete_through","u.occurred_at>=l.complete_through");assert_ne!(q,BULK);watermark(&q)}
#[test] #[ignore] fn bulk_mutant_tie(){let q=BULK.replace("rowid DESC","rowid ASC");assert_ne!(q,BULK);watermark(&q)}
#[test] #[ignore] fn bulk_mutant_clamp(){let q=BULK.replace("MAX(c.amount-COALESCE(u.used,0),0)","(c.amount-COALESCE(u.used,0))");assert_ne!(q,BULK);active(&q)}
#[test] #[ignore] fn bulk_mutant_closed(){let q=BULK.replace("WHERE j.state NOT IN ('CLOSED','EXPIRED')","WHERE 1=1");assert_ne!(q,BULK);active(&q)}
#[test] fn bulk_empty_deficit_overflow(){
 let (_d,mut s)=fixture(0,0);assert!(compare(&mut s,T,BULK).is_empty());
 let (_d,mut s)=fixture(1,0);
 insert_usage(&s,"over",None,"m0000",1000001,T);
 assert_eq!(compare(&mut s,T,BULK)[0].available,-11);
 insert_usage(&s,"overflow",None,"m0000",i64::MAX,T);
 assert!(s.balances(T).is_err());assert!(bulk(&mut s,T,BULK).is_err());
 let (_d,mut s)=fixture(1,0);
 insert_usage(&s,"over",None,"m0000",1,T);report(&s,"over","m0000",i64::MAX,None,T);
 assert!(s.balances(T).is_err());assert!(bulk(&mut s,T,BULK).is_err());
}
#[test] fn bulk_histories(){
 let (_d,mut s)=fixture(12,15);
 for i in 0..30{
  let meter=format!("m{:04}",i%12);
  insert_usage(&s,&format!("new{i}"),None,&meter,i+1,T+20+i);
  if i%4==0{report(&s,&format!("newpr{i}"),&meter,100+i,Some(T+20+i),T+21+i);}
  if i%3==0{s.db.execute("UPDATE jobs SET state='CLOSED' WHERE id=?1",[format!("j{:04}-0000",i%12)]).unwrap();}
  compare(&mut s,T+20+i,BULK);
 }
}
fn cpu()->f64{
 let mut t:libc::timespec=unsafe{std::mem::zeroed()};
 assert_eq!(unsafe{libc::clock_gettime(libc::CLOCK_PROCESS_CPUTIME_ID,&mut t)},0);
 t.tv_sec as f64*1000.0+t.tv_nsec as f64/1e6
}
fn plan(s:&Store,label:&str){
 let mut stmt=s.db.prepare(&format!("EXPLAIN QUERY PLAN {BULK}")).unwrap();
 let lines:Vec<String>=stmt.query_map([],|r|r.get(3)).unwrap().collect::<rusqlite::Result<_>>().unwrap();
 println!("PLAN,{label},{}",serde_json::to_string(&lines).unwrap());
 let lines:Vec<String>=s.db.prepare("EXPLAIN QUERY PLAN SELECT COALESCE(SUM(amount),0) FROM usage_events WHERE job_id=?1 AND meter_id=?2")
 .unwrap().query_map(["j","m"],|r|r.get(3)).unwrap().collect::<rusqlite::Result<_>>().unwrap();
 println!("PLAN,original-{label},{}",serde_json::to_string(&lines).unwrap());
}
fn index(s:&Store,on:bool){
 s.db.execute_batch(if on{"CREATE INDEX IF NOT EXISTS ix_exp_usage_meter_job ON usage_events(meter_id,job_id);"}else{"DROP INDEX IF EXISTS ix_exp_usage_meter_job;"}).unwrap();
}
#[test] #[ignore] fn bulk_benchmark(){
 println!("SQLITE,{}",rusqlite::version());
 for n in [3,30,300]{
  for j in [0,15,50]{
   let (_d,mut s)=fixture(n,j);
   let counts: (i64,i64,i64)=s.db.query_row("SELECT (SELECT COUNT(*) FROM usage_events),(SELECT COUNT(*) FROM claims),(SELECT COUNT(*) FROM claims c JOIN jobs j ON j.id=c.job_id WHERE j.state NOT IN ('CLOSED','EXPIRED'))",[],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?))).unwrap();
   let expected=serde_json::to_value(compare(&mut s,T+50,BULK)).unwrap();
   if n==30&&j==15{plan(&s,"without-index");index(&s,true);plan(&s,"with-index");index(&s,false);}
   for rep in 0..7{
    for on in if rep%2==0{[false,true]}else{[true,false]}{
     index(&s,on);
     // Warm both execution paths after DDL, outside the timed interval.
     compare(&mut s,T+50,BULK);
     for name in if rep%2==0{["original","bulk"]}else{["bulk","original"]}{
      let t=Instant::now();let c=cpu();
      let result=if name=="original"{s.balances(T+50).unwrap()}else{bulk(&mut s,T+50,BULK).unwrap()};
      let cpu_ms=cpu()-c;let ms=t.elapsed().as_secs_f64()*1000.0;
      assert_eq!(serde_json::to_value(result).unwrap(),expected);
      println!("READ,{n},{j},{rep},{on},{name},{ms:.6},{cpu_ms:.6},{},{},{}",counts.0,counts.1,counts.2);
     }
    }
   }
  }
 }
 // Isolate index write cost on fresh copies of the existing ledger.
 for rep in 0..7{
  for on in if rep%2==0{[false,true]}else{[true,false]}{
   let (_d,mut s)=fixture(30,50);index(&s,on);
   let t=Instant::now();let c=cpu();
   let tx=s.db.transaction_with_behavior(TransactionBehavior::Immediate).unwrap();
   for i in 0..300{
    tx.execute("INSERT INTO usage_events VALUES (?1,NULL,?2,1,?3,'synthetic')",params![format!("write{i}"),format!("m{:04}",i%30),T+99]).unwrap();
   }
   tx.commit().unwrap();let cpu_ms=cpu()-c;let ms=t.elapsed().as_secs_f64()*1000.0;
   assert_eq!(compare(&mut s,T+99,BULK).len(),30);
   println!("WRITE,{rep},{on},300,{ms:.6},{cpu_ms:.6}");
  }
 }
}
