// Test-only connection-bound diagnostic snapshot. Never an admission gate.
use super::*;
use std::collections::BTreeMap;

fn bump(id:&str)->String{
 format!("INSERT INTO exp_meter_revision(meter_id,rev) VALUES ({id},1) ON CONFLICT(meter_id) DO UPDATE SET rev=rev+1;")
}
fn install(s:&Store,mutant:&str){
 s.db.execute_batch("CREATE TABLE exp_meter_revision(meter_id TEXT PRIMARY KEY,rev INTEGER NOT NULL CHECK(typeof(rev)='integer' AND rev>0));
 INSERT INTO exp_meter_revision SELECT id,1 FROM meters;").unwrap();
 for (table,col) in [("meters","id"),("claims","meter_id"),("usage_events","meter_id"),("provider_reports","meter_id")]{
  for action in ["INSERT","UPDATE","DELETE"]{
   let mut body=String::new();
   if action!="INSERT" && !(mutant=="old-side"&&table=="usage_events"&&action=="UPDATE") &&
      !(mutant=="report-delete"&&table=="provider_reports"&&action=="DELETE"){
    body.push_str(&bump(&format!("OLD.{col}")));
   }
   if action!="DELETE"{body.push_str(&bump(&format!("NEW.{col}")));}
   if body.is_empty(){body="SELECT 1;".into();}
   s.db.execute_batch(&format!("CREATE TRIGGER exp_{table}_{action} AFTER {action} ON {table} BEGIN {body} END;")).unwrap();
  }
 }
 if mutant!="job-state"{
  // State affects all claims, not just the environment account.
  s.db.execute_batch("CREATE TRIGGER exp_jobs_state AFTER UPDATE OF state ON jobs WHEN OLD.state<>NEW.state BEGIN
   INSERT INTO exp_meter_revision(meter_id,rev) SELECT meter_id,1 FROM claims WHERE job_id=NEW.id
   ON CONFLICT(meter_id) DO UPDATE SET rev=rev+1;
   END;").unwrap();
 }
}
#[derive(Clone)]
struct Entry{rev:i64,meter:Meter,balance:Balance}
struct Diagnostic<'a>{store:&'a mut Store,cache:BTreeMap<String,Entry>,mutant:String}
impl<'a> Diagnostic<'a>{
 fn new(store:&'a mut Store,mutant:&str)->Self{Self{store,cache:BTreeMap::new(),mutant:mutant.into()}}
 fn read(&mut self,at:i64)->Result<(Vec<Balance>,usize)>{
  let result=self.inner(at);
  if result.is_err(){self.cache.clear();}
  result
 }
 fn inner(&mut self,at:i64)->Result<(Vec<Balance>,usize)>{
  let tx=self.store.db.transaction_with_behavior(TransactionBehavior::Deferred)?;
  let versions={
   let mut q=tx.prepare("SELECT m.id,r.rev FROM meters m LEFT JOIN exp_meter_revision r ON r.meter_id=m.id ORDER BY m.id")?;
   let rows=q.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,Option<i64>>(1)?)))?;
   rows.collect::<rusqlite::Result<Vec<_>>>()?
  };
  let mut next=BTreeMap::new();let mut out=Vec::new();let mut changed=0;
  for (id,rev) in versions{
   let rev=rev.filter(|v|*v>0).ok_or_else(||Error::Invalid("missing revision".into()))?;
   let entry=match self.cache.get(&id){
    Some(e) if e.rev==rev=>{
     let mut e=e.clone();
     if self.mutant!="freshness"{e.balance.fresh=e.meter.fresh(at);}
     e
    },
    _=>{
     changed+=1;
     Entry{rev,meter:Store::meter(&tx,&id)?,balance:Store::balance(&tx,&id,at)?}
    }
   };
   out.push(entry.balance.clone());next.insert(id,entry);
  }
  tx.commit()?;self.cache=next;Ok((out,changed))
 }
}
fn compare(d:&mut Diagnostic<'_>,at:i64,expected:usize)->Vec<Balance>{
 let (actual,n)=d.read(at).unwrap();
 let full=bulk(d.store,at,BULK).unwrap();
 assert_eq!(serde_json::to_value(&actual).unwrap(),serde_json::to_value(full).unwrap(),"complete diagnostic vector");
 assert_eq!(n,expected,"recomputed meter count");actual
}
fn histories(mutant:&str){
 let (_dir,mut s)=fixture(3,0);install(&s,mutant);
 let mut d=Diagnostic::new(&mut s,mutant);
 compare(&mut d,T,3);compare(&mut d,T+1,0);
 insert_usage(d.store,"u",None,"m0000",7,T+2);
 assert_eq!(compare(&mut d,T+2,1)[0].local_observed,7);
 d.store.db.execute("UPDATE usage_events SET meter_id='m0001',amount=9 WHERE id='u'",[]).unwrap();
 let v=compare(&mut d,T+3,2);assert_eq!((v[0].local_observed,v[1].local_observed),(0,9));
 d.store.db.execute("DELETE FROM usage_events WHERE id='u'",[]).unwrap();compare(&mut d,T+4,1);
 report(d.store,"p","m0001",20,Some(T+1),T+5);
 report(d.store,"p2","m0001",30,None,T+5);
 assert_eq!(compare(&mut d,T+5,1)[1].provider_reported,Some(30));
 d.store.db.execute("UPDATE provider_reports SET complete_through=?1 WHERE id='p2'",[T+2]).unwrap();
 compare(&mut d,T+5,1);
 d.store.db.execute("DELETE FROM provider_reports WHERE id='p2'",[]).unwrap();
 assert_eq!(compare(&mut d,T+5,1)[1].provider_reported,Some(20));
 d.store.db.execute("DELETE FROM provider_reports WHERE id='p'",[]).unwrap();compare(&mut d,T+5,1);
 let v=compare(&mut d,T+1000,0);assert!(!v[0].fresh);
 assert!(compare(&mut d,T,0)[0].fresh);
 let raw:String=d.store.db.query_row("SELECT data FROM meters WHERE id='m0002'",[],|r|r.get(0)).unwrap();
 d.store.db.execute("UPDATE meters SET data=json_set(data,'$.limit',500,'$.guard',20,'$.ttl_seconds',10,'$.period','new') WHERE id='m0002'",[]).unwrap();
 let v=compare(&mut d,T+10,1);assert_eq!(v[2].available,480);assert!(!v[2].fresh);assert_eq!(v[2].period,"new");
 d.store.db.execute("DELETE FROM meters WHERE id='m0002'",[]).unwrap();assert_eq!(compare(&mut d,T,0).len(),2);
 d.store.db.execute("INSERT INTO meters VALUES ('m0002',?1)",[raw]).unwrap();
 assert_eq!(compare(&mut d,T,1).len(),3);
 {
  let tx=d.store.db.transaction_with_behavior(TransactionBehavior::Immediate).unwrap();
  tx.execute("INSERT INTO usage_events VALUES ('rollback',NULL,'m0000',99,?1,'synthetic')",[T]).unwrap();
  tx.rollback().unwrap();
 }
 compare(&mut d,T,0);
 let path=d.store.db.path().unwrap().to_string();
 let other=Connection::open(path).unwrap();
 other.execute("INSERT INTO usage_events VALUES ('external',NULL,'m0000',3,?1,'synthetic')",[T]).unwrap();
 assert_eq!(compare(&mut d,T,1)[0].local_observed,3);
 assert_eq!(d.store.observe_usage("external",None,"m0000",3,T,"synthetic").unwrap(),"USAGE_REPLAY");
 compare(&mut d,T,0);
 insert_usage(d.store,"overflow",None,"m0000",i64::MAX,T);
 assert!(d.read(T).is_err());assert!(d.cache.is_empty());
 assert!(bulk(d.store,T,BULK).is_err());
 d.store.db.execute("DELETE FROM usage_events WHERE id='overflow'",[]).unwrap();compare(&mut d,T,3);
 d.store.db.execute("DELETE FROM exp_meter_revision WHERE meter_id='m0000'",[]).unwrap();
 assert!(d.read(T).is_err());assert!(d.cache.is_empty());
}
fn lifecycle(mutant:&str){
 let (_dir,mut s)=fixture(3,4);install(&s,mutant);let mut d=Diagnostic::new(&mut s,mutant);
 compare(&mut d,T,3);
 d.store.db.execute("INSERT INTO claims VALUES ('j0000-0001','m0001',10)",[]).unwrap();
 compare(&mut d,T,1);
 d.store.db.execute("UPDATE claims SET amount=15 WHERE job_id='j0000-0001' AND meter_id='m0001'",[]).unwrap();compare(&mut d,T,1);
 d.store.db.execute("UPDATE claims SET meter_id='m0002' WHERE job_id='j0000-0001' AND meter_id='m0001'",[]).unwrap();compare(&mut d,T,2);
 d.store.db.execute("UPDATE jobs SET state='CLOSED' WHERE id='j0000-0001'",[]).unwrap();
 compare(&mut d,T,2);
 d.store.db.execute("UPDATE jobs SET state='RESERVED' WHERE id='j0000-0001'",[]).unwrap();compare(&mut d,T,2);
 d.store.db.execute("UPDATE jobs SET state='EXPIRED' WHERE id='j0000-0001'",[]).unwrap();compare(&mut d,T,2);
 d.store.db.execute("DELETE FROM claims WHERE job_id='j0000-0001' AND meter_id='m0002'",[]).unwrap();compare(&mut d,T,1);
}
#[test] fn affected_histories(){histories("")}
#[test] fn affected_lifecycle(){lifecycle("")}
#[test] #[ignore] fn affected_mutant_old_side(){histories("old-side")}
#[test] #[ignore] fn affected_mutant_report_delete(){histories("report-delete")}
#[test] #[ignore] fn affected_mutant_freshness(){histories("freshness")}
#[test] #[ignore] fn affected_mutant_job_state(){lifecycle("job-state")}

fn write_step(s:&mut Store,n:usize,i:usize,kind:&str){
 let tx=s.db.transaction_with_behavior(TransactionBehavior::Immediate).unwrap();
 let count=match kind{"unchanged"=>0,"sparse"=>1,"dense"=>n,_=>unreachable!()};
 for j in 0..count{
  let meter=if kind=="sparse"{i%n}else{j};
  tx.execute("INSERT INTO usage_events VALUES (?1,NULL,?2,1,?3,'synthetic')",
   params![format!("new-{i}-{j}"),format!("m{meter:04}"),T+i as i64]).unwrap();
 }
 tx.commit().unwrap();
}
fn run(n:usize,kind:&str,arm:&str,verify:bool)->(f64,f64,usize,Value){
 let (_dir,mut s)=fixture(n,15);index(&s,true);
 s.db.execute_batch("CREATE INDEX exp_claims_meter ON claims(meter_id,job_id);").unwrap();
 if arm!="bulk"{install(&s,"");}
 let mut d=Diagnostic::new(&mut s,"");
 let t=Instant::now();let c=cpu();let mut recomputed=0;let mut out=vec![];
 for i in 0..30{
  write_step(d.store,n,i,kind);
  let at=T+i as i64;
  if arm=="affected"{
   let (v,k)=d.read(at).unwrap();out=v;recomputed+=k;
   if verify{
    assert_eq!(serde_json::to_value(&out).unwrap(),serde_json::to_value(bulk(d.store,at,BULK).unwrap()).unwrap());
    assert_eq!(k,if i==0||kind=="dense"{n}else if kind=="sparse"{1}else{0});
   }
  }else{out=bulk(d.store,at,BULK).unwrap();recomputed+=n;}
 }
 let cm=cpu()-c;let wall=t.elapsed().as_secs_f64()*1000.0;
 (wall,cm,recomputed,serde_json::to_value(out).unwrap())
}
#[test] #[ignore] fn affected_bench(){
 println!("SQLITE,{}",rusqlite::version());
 let arms=["bulk","bulk-triggers","affected"];
 for n in [3,30,300]{
  for kind in ["unchanged","sparse","dense"]{
   let (_,_,_,expected)=run(n,kind,"affected",true);
   for rep in 0..7{
    for k in 0..3{
     let arm=arms[(rep+k)%3];
     let (w,c,recomputed,out)=run(n,kind,arm,false);
     assert_eq!(out,expected);
     println!("HISTORY,{n},{kind},{rep},{arm},{w:.6},{c:.6},{recomputed}");
    }
   }
  }
 }
}
