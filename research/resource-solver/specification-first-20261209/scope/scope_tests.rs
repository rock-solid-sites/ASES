// Included inside the previous transaction experiment's tests module.
use super::scope_experiment as sc;
use crate::access::{Grant,Policy};
fn scope_policy(s:&mut Store)->Policy{
 let mut callers=Vec::new();
 for (uid,role,accounts,project) in [
  (1,"viewer",vec!["a"],"project"),(2,"viewer",vec!["a","b","c"],"project"),
  (3,"collector",vec!["b"],"project"),(4,"collector",vec!["a"],"project"),
  (5,"collector",vec!["b"],"other"),(6,"collector",vec!["b"],"project"),
  (7,"viewer",vec!["b"],"project"),(8,"collector",vec!["a","b","c"],"project"),
  (9,"viewer",vec!["b","c"],"project"),
 ]{
  for a in &accounts{s.db.execute("INSERT INTO exp_caller VALUES (?1,?2,?3)",params![format!("uid:{uid}"),project,a]).unwrap();}
  callers.push(Grant{uid,role:role.into(),accounts:accounts.into_iter().map(str::to_string).collect(),projects:vec![project.into()]});
 }
 Policy{administrators:vec![],callers}
}
fn scoped_running(s:&mut Store,p:&Proposal){
 bind(s,&p.job_id);reserve(s,p);let rev=revision(s);
 s.acknowledge(&p.job_id,"ack",rev,T).unwrap();
 s.launch_mock(&p.job_id,"mock",T+1).unwrap();
}
fn model_receipt()->sc::Receipt{
 sc::Receipt{id:"receipt-b".into(),job:"j".into(),attempt:"mock".into(),
  binding:sc::Binding{meter:"model".into(),owner:"b".into(),payer:"payer-b".into(),provider:"grove".into(),product:"fixture".into(),period:"period".into(),unit:"symbolic-request".into(),route:"route".into()},
  amount:25,occurred:T+2,received:T+8,source:"fixture:grove".into()}
}
fn view_state(s:&mut Store)->(Value,Vec<Value>,Vec<i64>){
 (s.job("j").unwrap(),s.event_log(Some("j")).unwrap(),balances(s))
}
fn assert_receipt_refused(s:&mut Store,policy:&Policy,uid:u32,r:&sc::Receipt){
 let before=view_state(s);assert!(sc::receipt(s,policy,uid,r).is_err());assert_eq!(view_state(s),before);
}
#[test] fn scoped_full_view_requires_all_owners(){
 let (_d,_path,mut s,p)=setup();let policy=scope_policy(&mut s);scoped_running(&mut s,&p);
 let missing=sc::full_view(&mut s,&policy,1,"absent").unwrap_err().to_string();
 for uid in [1,3,4,5,7,999]{assert_eq!(sc::full_view(&mut s,&policy,uid,"j").unwrap_err().to_string(),missing);}
 let full=sc::full_view(&mut s,&policy,2,"j").unwrap();
 assert_eq!(full["job"],s.job("j").unwrap());assert_eq!(full["events"],json!(s.event_log(Some("j")).unwrap()));
 s.db.execute("DELETE FROM exp_caller WHERE principal='uid:2' AND account='b'",[]).unwrap();
 assert_eq!(sc::full_view(&mut s,&policy,2,"j").unwrap_err().to_string(),missing);
 // Corrupt membership, despite full grants, must not disclose partial job.
 s.db.execute("DELETE FROM claims WHERE job_id='j' AND meter_id='model'",[]).unwrap();
 assert_eq!(sc::full_view(&mut s,&policy,8,"j").unwrap_err().to_string(),missing);
}
#[test] fn scoped_environment_owner_even_without_claim(){
 let (_d,_path,mut s,mut p)=setup();let policy=scope_policy(&mut s);
 p.claims.remove(0);scoped_running(&mut s,&p);
 assert!(sc::full_view(&mut s,&policy,9,"j").is_err());
 assert!(sc::full_view(&mut s,&policy,2,"j").is_ok());
}
#[test] fn scoped_receipt_roles_and_binding(){
 let (_d,_path,mut s,p)=setup();let policy=scope_policy(&mut s);scoped_running(&mut s,&p);
 let r=model_receipt();
 for uid in [1,2,4,5,7,999]{assert_receipt_refused(&mut s,&policy,uid,&r);}
 for field in ["attempt","payer","owner","unit","route","meter","period","provider","product","source","before","future","zero"]{
  let mut bad=r.clone();
  match field{
   "attempt"=>bad.attempt="other".into(),"payer"=>bad.binding.payer="other".into(),
   "owner"=>bad.binding.owner="a".into(),"unit"=>bad.binding.unit="other".into(),
   "route"=>bad.binding.route="other".into(),"meter"=>bad.binding.meter="disk".into(),
   "period"=>bad.binding.period="other".into(),"provider"=>bad.binding.provider="other".into(),
   "product"=>bad.binding.product="other".into(),"source"=>bad.source="other".into(),
   "before"=>bad.occurred=T,"future"=>bad.occurred=T+9,"zero"=>bad.amount=0,_=>unreachable!()
  }
  assert_receipt_refused(&mut s,&policy,3,&bad);
 }
 assert!(sc::full_view(&mut s,&policy,3,"j").is_err());
 assert_eq!(sc::receipt(&mut s,&policy,3,&r).unwrap(),"USAGE_RECORDED");
 assert_eq!(balances(&mut s),vec![60,25,900]);
}
#[test] fn scoped_late_overrun_and_replay(){
 let (_d,path,mut s,p)=setup();let policy=scope_policy(&mut s);scoped_running(&mut s,&p);
 s.finalize("j","completed",T+3).unwrap();
 // Later observed actual use is not an admission request; expired entitlement cannot erase it.
 s.db.execute("UPDATE accounts SET data=json_set(data,'$.entitlement_status','expired') WHERE id='b'",[]).unwrap();
 let r=model_receipt();
 assert_eq!(sc::receipt(&mut s,&policy,3,&r).unwrap(),"USAGE_RECORDED");
 assert_eq!(balances(&mut s),vec![100,25,1000]);
 let job=s.job("j").unwrap();let model=job["meters"].as_array().unwrap().iter().find(|v|v["meter"]=="model").unwrap();
 assert_eq!(model["observed"],25);assert_eq!(model["overrun"],5);
 drop(s);let mut s=Store::open(&path).unwrap();
 assert_eq!(sc::receipt(&mut s,&policy,3,&r).unwrap(),"USAGE_REPLAY");
 assert_eq!(balances(&mut s),vec![100,25,1000]);
 let mut changed=r.clone();changed.received+=1;assert_receipt_refused(&mut s,&policy,3,&changed);
 changed=r.clone();changed.amount+=1;assert_receipt_refused(&mut s,&policy,3,&changed);
 assert!(s.observe_usage("bypass",Some("j"),"core",1,T+3,"synthetic").is_err());
 assert!(sc::external(&mut s,&policy,4,"project","outside","model",3,T+9,"fixture:grove").is_err());
 assert_eq!(sc::external(&mut s,&policy,3,"project","outside","model",3,T+9,"fixture:grove").unwrap(),"USAGE_RECORDED");
 assert_eq!(sc::external(&mut s,&policy,3,"project","outside","model",3,T+9,"fixture:grove").unwrap(),"USAGE_REPLAY");
 assert_eq!(balances(&mut s),vec![100,22,1000]);
 let external_job:Option<String>=s.db.query_row("SELECT job_id FROM usage_events WHERE id='outside'",[],|row|row.get(0)).unwrap();
 assert!(external_job.is_none());
 let mut collision=r.clone();collision.id="outside".into();assert_receipt_refused(&mut s,&policy,3,&collision);
}
#[test] fn scoped_revocation_and_replacement(){
 let (_d,_path,mut s,p)=setup();let policy=scope_policy(&mut s);scoped_running(&mut s,&p);
 let r=model_receipt();
 s.db.execute("DELETE FROM exp_caller WHERE principal='uid:3' AND account='b'",[]).unwrap();
 assert_receipt_refused(&mut s,&policy,3,&r);
 assert_eq!(sc::receipt(&mut s,&policy,6,&r).unwrap(),"USAGE_RECORDED");
 assert_receipt_refused(&mut s,&policy,3,&r);
 assert_eq!(sc::receipt(&mut s,&policy,6,&r).unwrap(),"USAGE_REPLAY");
}
#[test] fn scoped_receipt_snapshot_and_legacy_collision(){
 let (_d,_path,mut s,p)=setup();let policy=scope_policy(&mut s);scoped_running(&mut s,&p);
 let r=model_receipt();
 // Current proposal-binding mutation must not retroactively replace the retained launch binding.
 s.db.execute("UPDATE exp_binding SET route='new-route' WHERE job='j' AND meter='model'",[]).unwrap();
 let mut changed=r.clone();changed.binding.route="new-route".into();assert_receipt_refused(&mut s,&policy,3,&changed);
 assert_eq!(sc::receipt(&mut s,&policy,3,&r).unwrap(),"USAGE_RECORDED");
 // Loss of retained binding is detectable.
 s.db.execute("DELETE FROM events WHERE kind='EXP_ATTEMPT_BINDING' AND job_id='j'",[]).unwrap();
 let mut new=r.clone();new.id="other-receipt".into();assert_receipt_refused(&mut s,&policy,3,&new);
}
#[test] fn scoped_concurrent_receipt_once(){
 let (_d,path,mut s,p)=setup();let policy=scope_policy(&mut s);scoped_running(&mut s,&p);
 let policy=Arc::new(policy);let barrier=Arc::new(Barrier::new(2));
 let handles:Vec<_>=(0..2).map(|_|{
  let path=path.clone();let policy=policy.clone();let barrier=barrier.clone();
  std::thread::spawn(move||{let mut s=Store::open(path).unwrap();barrier.wait();sc::receipt(&mut s,&policy,3,&model_receipt()).unwrap()})
 }).collect();
 let mut results:Vec<_>=handles.into_iter().map(|h|h.join().unwrap()).collect();results.sort();
 assert_eq!(results,vec!["USAGE_RECORDED","USAGE_REPLAY"]);
 assert_eq!(balances(&mut s),vec![60,25,900]);
 assert_eq!(s.event_log(Some("j")).unwrap().iter().filter(|v|v["kind"]=="EXP_RECEIPT").count(),1);
}
