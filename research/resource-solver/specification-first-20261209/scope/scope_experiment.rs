// Mock-only scope and receipt qualification. No public endpoint.
use super::*;
use crate::access::{Grant,Policy};

fn denied()->Error {Error::Invalid("composite operation unavailable".into())}
fn grant(policy:&Policy,uid:u32)->Result<Grant>{
 let g=policy.grant(uid).map_err(|_|denied())?;
 if g.role=="admin"{return Err(denied());} // deliberately scoped non-admin domain
 Ok(g)
}
fn scoped(tx:&Transaction<'_>,g:&Grant,project:&str,owner:&str)->Result<bool>{
 if !g.projects.iter().any(|p|p==project) || !g.accounts.iter().any(|a|a==owner){return Ok(false);}
 Ok(tx.query_row("SELECT EXISTS(SELECT 1 FROM exp_caller WHERE principal=?1 AND project=?2 AND account=?3)",
  params![format!("uid:{}",g.uid),project,owner],|r|r.get(0))?)
}
fn proposal(tx:&Transaction<'_>,job:&str)->Result<Proposal>{
 let raw:Option<String>=tx.query_row("SELECT proposal FROM jobs WHERE id=?1",[job],|r|r.get(0)).optional()?;
 let p:Proposal=serde_json::from_str(&raw.ok_or_else(denied)?)?;
 if p.job_id!=job || !applies(tx,job)?{return Err(denied());}
 p.verify()?;
 let n:i64=tx.query_row("SELECT COUNT(*) FROM claims WHERE job_id=?1",[job],|r|r.get(0))?;
 if n!=p.claims.len() as i64 || n==0{return Err(denied());}
 for c in &p.claims{
  let held:Option<i64>=tx.query_row("SELECT amount FROM claims WHERE job_id=?1 AND meter_id=?2",params![job,c.meter_id],|r|r.get(0)).optional()?;
  if held!=Some(as_i64(c.amount,"claim")?){return Err(denied());}
 }
 Ok(p)
}
pub(super) fn full_view(s:&mut Store,policy:&Policy,uid:u32,job:&str)->Result<Value>{
 let g=grant(policy,uid)?;
 let tx=s.db.transaction_with_behavior(TransactionBehavior::Deferred)?;
 let p=proposal(&tx,job).map_err(|_|denied())?;
 let env=Store::env(&tx,&p.environment_id).map_err(|_|denied())?;
 if env.account!=p.account_id || !scoped(&tx,&g,&p.project_id,&p.account_id)?{return Err(denied());}
 for c in &p.claims{
  let m=Store::meter(&tx,&c.meter_id).map_err(|_|denied())?;
  if !scoped(&tx,&g,&p.project_id,&m.account)? {return Err(denied());} // MUTATE_FULL_SCOPE
 }
 let result=json!({"job":Store::job_on(&tx,job)?,"events":Store::events_on(&tx,Some(job))?});
 tx.commit()?;Ok(result)
}

#[derive(Clone,Debug,Serialize,Deserialize,PartialEq,Eq)]
pub(super) struct Binding{
 pub meter:String,pub owner:String,pub payer:String,pub provider:String,pub product:String,
 pub period:String,pub unit:String,pub route:String
}
#[derive(Clone,Debug,Serialize,Deserialize)]
struct AttemptBinding{attempt:String,bindings:Vec<Binding>}
pub(super) fn bind_attempt(tx:&Transaction<'_>,p:&Proposal,attempt:&str,at:i64)->Result<()>{
 let mut bindings=Vec::new();
 for c in &p.claims{
  let m=Store::meter(tx,&c.meter_id)?;
  let raw:String=tx.query_row("SELECT data FROM accounts WHERE id=?1",[&m.account],|r|r.get(0))?;
  let a:catalog::Account=serde_json::from_str(&raw)?;
  let b:Binding=tx.query_row("SELECT meter,owner,payer,provider,product,period,unit,route FROM exp_binding WHERE job=?1 AND meter=?2",
   params![p.job_id,c.meter_id],|r|Ok(Binding{meter:r.get(0)?,owner:r.get(1)?,payer:r.get(2)?,provider:r.get(3)?,product:r.get(4)?,period:r.get(5)?,unit:r.get(6)?,route:r.get(7)?}))?;
  if (&b.owner,&b.payer,&b.provider,&b.product,&b.period,&b.unit)!=(&m.account,&a.payer_ref,&m.provider,&m.product,&m.period,&m.unit){
   return Err(denied());
  }
  bindings.push(b);
 }
 Store::log(tx,&format!("exp-attempt:{}:{attempt}",p.job_id),Some(&p.job_id),"EXP_ATTEMPT_BINDING",at,
  serde_json::to_value(AttemptBinding{attempt:attempt.into(),bindings})?)
}

#[derive(Clone,Debug,Serialize,Deserialize)]
pub(super) struct Receipt{
 pub id:String,pub job:String,pub attempt:String,pub binding:Binding,pub amount:u64,
 pub occurred:i64,pub received:i64,pub source:String
}
pub(super) fn receipt(s:&mut Store,policy:&Policy,uid:u32,r:&Receipt)->Result<String>{
 let g=grant(policy,uid)?;
 if g.role!="collector"{return Err(denied());}
 check_id(&r.id,"receipt")?;check_id(&r.job,"job")?;check_id(&r.attempt,"attempt")?;
 nonblank(&r.source,"source")?;
 let n=as_i64(r.amount,"usage")?;
 if n<=0 || r.occurred>r.received{return Err(denied());}
 let tx=s.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
 let p=proposal(&tx,&r.job).map_err(|_|denied())?;
 let m=Store::meter(&tx,&r.binding.meter).map_err(|_|denied())?;
 if !scoped(&tx,&g,&p.project_id,&m.account)?{return Err(denied());}
 let (state,attempt):(String,Option<String>)=tx.query_row("SELECT state,launch_id FROM jobs WHERE id=?1",[&r.job],|row|Ok((row.get(0)?,row.get(1)?)))?;
 let attempt=attempt.ok_or_else(denied)?;
 if !matches!(state.as_str(),"RUNNING"|"CLOSED"){return Err(denied());}
 if attempt!=r.attempt {return Err(denied());} // MUTATE_ATTEMPT
 let mock:Option<(i64,String)>=tx.query_row("SELECT at,payload FROM events WHERE id=?1 AND job_id=?2 AND kind='MOCK_LAUNCH'",
  params![format!("{}:launch:{attempt}",r.job),r.job],|row|Ok((row.get(0)?,row.get(1)?))).optional()?;
 let (launched,raw)=mock.ok_or_else(denied)?;
 let v:Value=serde_json::from_str(&raw)?;
 if v["launch_id"].as_str()!=Some(attempt.as_str()) || v["external_provider_launch"].as_bool()!=Some(false) || r.occurred<launched{return Err(denied());}
 let raw:Option<String>=tx.query_row("SELECT payload FROM events WHERE id=?1 AND job_id=?2 AND kind='EXP_ATTEMPT_BINDING'",
  params![format!("exp-attempt:{}:{attempt}",r.job),r.job],|row|row.get(0)).optional()?;
 let snapshot:AttemptBinding=serde_json::from_str(&raw.ok_or_else(denied)?)?;
 if snapshot.attempt!=attempt || snapshot.bindings.len()!=p.claims.len() || !p.claims.iter().any(|c|c.meter_id==r.binding.meter){return Err(denied());}
 let matching:Vec<_>=snapshot.bindings.iter().filter(|b|b.meter==r.binding.meter).collect();
 if matching.len()!=1 || matching[0]!=&r.binding || m.account!=r.binding.owner || r.source!=format!("fixture:{}",r.binding.provider){return Err(denied());}
 // The envelope's immutable receipt timestamp is not a server arrival timestamp.
 // Collector identity is authority, not part of provider receipt identity.
 let envelope=serde_json::to_value(r)?;
 let eid=format!("exp-receipt:{}",r.id);
 let old:Option<String>=tx.query_row("SELECT payload FROM events WHERE id=?1 AND job_id=?2 AND kind='EXP_RECEIPT'",
  params![eid,r.job],|row|row.get(0)).optional()?;
 if let Some(old)=old{
  let prior:Value=serde_json::from_str(&old)?;
  if prior!=envelope {return Err(denied());} // MUTATE_REPLAY
  let exact:i64=tx.query_row("SELECT EXISTS(SELECT 1 FROM usage_events WHERE id=?1 AND job_id=?2 AND meter_id=?3 AND amount=?4 AND occurred_at=?5 AND source=?6)",
    params![r.id,r.job,r.binding.meter,n,r.occurred,r.source],|row|row.get(0))?;
  if exact!=1{return Err(denied());}
  tx.commit()?;return Ok("USAGE_REPLAY".into());
 }
 let existing:i64=tx.query_row("SELECT EXISTS(SELECT 1 FROM usage_events WHERE id=?1)",[&r.id],|row|row.get(0))?;
 if existing!=0{return Err(denied());}
 let result=Store::record_usage_tx(&tx,&r.id,Some(&r.job),&r.binding.meter,n,r.occurred,&r.source)?;
 Store::log(&tx,&eid,Some(&r.job),"EXP_RECEIPT",r.received,envelope)?;
 tx.commit()?;Ok(result)
}
pub(super) fn external(s:&mut Store,policy:&Policy,uid:u32,project:&str,id:&str,meter:&str,amount:u64,at:i64,source:&str)->Result<String>{
 let g=grant(policy,uid)?;if g.role!="collector"{return Err(denied());}
 check_id(id,"usage")?;check_id(meter,"meter")?;nonblank(source,"source")?;
 let n=as_i64(amount,"usage")?;if n<=0{return Err(denied());}
 let tx=s.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
 let m=Store::meter(&tx,meter).map_err(|_|denied())?;
 if !scoped(&tx,&g,project,&m.account)? || source!=format!("fixture:{}",m.provider){return Err(denied());}
 let result=Store::record_usage_tx(&tx,id,None,meter,n,at,source)?;
 tx.commit()?;Ok(result)
}
