// Experimental diagnostic policy; no authorization or production entry point.
use super::*;

#[derive(Debug,PartialEq,Eq,Clone,Copy)]
enum PathKind { Bulk, Sparse }
struct Adaptive<'a>{store:&'a mut Store,cache:BTreeMap<String,Entry>,ready:bool,mutant:String}
impl<'a> Adaptive<'a>{
 fn new(store:&'a mut Store,mutant:&str)->Self{Self{store,cache:BTreeMap::new(),ready:false,mutant:mutant.into()}}
 fn read(&mut self,at:i64)->Result<(Vec<Balance>,usize,PathKind)>{self.read_hook(at,||{})}
 fn read_hook<F:FnOnce()>(&mut self,at:i64,hook:F)->Result<(Vec<Balance>,usize,PathKind)>{
  let result=self.inner(at,hook);
  if result.is_err(){self.cache.clear();self.ready=false;}
  result
 }
 fn inner<F:FnOnce()>(&mut self,at:i64,hook:F)->Result<(Vec<Balance>,usize,PathKind)>{
  let tx=self.store.db.transaction_with_behavior(TransactionBehavior::Deferred)?;
  let versions={
   let mut q=tx.prepare("SELECT m.id,r.rev FROM meters m LEFT JOIN exp_meter_revision r ON r.meter_id=m.id ORDER BY m.id")?;
   let rows=q.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,Option<i64>>(1)?)))?;
   let mut v=BTreeMap::new();
   for row in rows{
    let (id,rev)=row?;
    let rev=if self.mutant=="skip-version"{rev.unwrap_or(0)}else{rev.filter(|r|*r>0).ok_or_else(||Error::Invalid("missing revision".into()))?};
    v.insert(id,rev);
   }
   v
  };
  // All subsequent reads are from the very same established SQLite snapshot.
  hook();
  let dirty=versions.iter().filter(|(id,r)|self.cache.get(*id).is_none_or(|e|e.rev!=**r)).count();
  let n=versions.len();
  let dense=if self.mutant=="strict-threshold"{dirty.saturating_mul(10)>=n}else{dirty.saturating_mul(10)>n};
  let path=if !self.ready||dense{PathKind::Bulk}else{PathKind::Sparse};
  let mut next=BTreeMap::new();let mut out=Vec::with_capacity(n);
  match path{
   PathKind::Bulk=>{
    // Exact previously qualified set-oriented query; same checked assembly.
    let mut stmt=tx.prepare(BULK)?;
    let mut rows=stmt.query([])?;
    while let Some(r)=rows.next()?{
     let id:String=r.get(0)?;
     let m:Meter=serde_json::from_str(&r.get::<_,String>(1)?)?;
     let rev=*versions.get(&id).ok_or_else(||Error::Invalid("bulk membership mismatch".into()))?;
     let b=Store::balance_from_totals(m.clone(),&id,at,r.get(2)?,r.get(3)?,r.get(4)?,r.get(5)?,r.get(6)?)?;
     out.push(b.clone());next.insert(id,Entry{rev,meter:m,balance:b});
    }
    if next.len()!=n{return Err(Error::Invalid("bulk membership mismatch".into()));}
   },
   PathKind::Sparse=>{
    for (id,rev) in &versions{
     let e=match self.cache.get(id){
      Some(e) if e.rev==*rev=>{let mut e=e.clone();e.balance.fresh=e.meter.fresh(at);e},
      _=>Entry{rev:*rev,meter:Store::meter(&tx,id)?,balance:Store::balance(&tx,id,at)?}
     };
     out.push(e.balance.clone());next.insert(id.clone(),e);
    }
   }
  }
  tx.commit()?;
  self.cache=if self.mutant=="drop-bulk-cache"&&path==PathKind::Bulk{BTreeMap::new()}else{next};
  self.ready=true;
  Ok((out,if path==PathKind::Bulk{n}else{dirty},path))
 }
}
fn exact(d:&mut Adaptive<'_>,at:i64,path:PathKind,count:usize)->Vec<Balance>{
 let (v,k,p)=d.read(at).unwrap();
 assert_eq!(serde_json::to_value(&v).unwrap(),serde_json::to_value(bulk(d.store,at,BULK).unwrap()).unwrap(),"complete adaptive vector");
 assert_eq!((p,k),(path,count),"adaptive branch and count");v
}
fn branch(mutant:&str){
 let (_dir,mut s)=fixture(10,0);install(&s,"");let mut d=Adaptive::new(&mut s,mutant);
 exact(&mut d,T,PathKind::Bulk,10);
 exact(&mut d,T,PathKind::Sparse,0);
 insert_usage(d.store,"one",None,"m0000",1,T);
 assert_eq!(exact(&mut d,T,PathKind::Sparse,1)[0].local_observed,1);
 insert_usage(d.store,"two",None,"m0000",2,T);
 insert_usage(d.store,"three",None,"m0001",3,T);
 exact(&mut d,T,PathKind::Bulk,10);
 exact(&mut d,T,PathKind::Sparse,0);
 let raw:String=d.store.db.query_row("SELECT data FROM meters WHERE id='m0009'",[],|r|r.get(0)).unwrap();
 d.store.db.execute("DELETE FROM meters WHERE id='m0009'",[]).unwrap();
 assert_eq!(exact(&mut d,T,PathKind::Sparse,0).len(),9);
 d.store.db.execute("INSERT INTO meters VALUES ('m0009',?1)",[raw]).unwrap();
 exact(&mut d,T,PathKind::Sparse,1);
 assert!(!exact(&mut d,T+1000,PathKind::Sparse,0)[0].fresh);
 assert!(exact(&mut d,T,PathKind::Sparse,0)[0].fresh);
 insert_usage(d.store,"overflow",None,"m0000",i64::MAX,T);
 assert!(d.read(T).is_err());assert!(!d.ready&&d.cache.is_empty());
 d.store.db.execute("DELETE FROM usage_events WHERE id='overflow'",[]).unwrap();
 exact(&mut d,T,PathKind::Bulk,10);
}
fn missing(mutant:&str){
 let (_dir,mut s)=fixture(10,0);install(&s,"");let mut d=Adaptive::new(&mut s,mutant);
 d.store.db.execute("DELETE FROM exp_meter_revision WHERE meter_id='m0000'",[]).unwrap();
 assert!(d.read(T).is_err(),"missing revision must fail even on cold bulk");
 assert!(!d.ready&&d.cache.is_empty());
}
#[test] fn adaptive_branch(){branch("")}
#[test] fn adaptive_missing(){missing("")}
#[test] fn adaptive_empty(){
 let (_dir,mut s)=fixture(0,0);install(&s,"");let mut d=Adaptive::new(&mut s,"");
 assert!(exact(&mut d,T,PathKind::Bulk,0).is_empty());assert!(exact(&mut d,T,PathKind::Sparse,0).is_empty());
}
#[test] fn adaptive_snapshot_interleave(){
 // WAL writer commits in the exact interval between revision scan and data reads.
 for dense in [false,true]{
  let (_dir,mut s)=fixture(10,0);install(&s,"");
  let other=Connection::open(s.db.path().unwrap()).unwrap();
  let mut d=Adaptive::new(&mut s,"");
  exact(&mut d,T,PathKind::Bulk,10);
  insert_usage(d.store,"before",None,"m0000",2,T);
  if dense{insert_usage(d.store,"before2",None,"m0001",4,T);}
  let before=serde_json::to_value(bulk(d.store,T,BULK).unwrap()).unwrap();
  let (v,k,p)=d.read_hook(T,||{
   other.execute("INSERT INTO usage_events VALUES ('during',NULL,'m0000',3,?1,'synthetic')",[T]).unwrap();
  }).unwrap();
  assert_eq!(serde_json::to_value(v).unwrap(),before,"one coherent pre-writer snapshot");
  assert_eq!((p,k),if dense{(PathKind::Bulk,10)}else{(PathKind::Sparse,1)});
  assert_eq!(exact(&mut d,T,PathKind::Sparse,1)[0].local_observed,5);
 }
}
#[test] #[ignore] fn adaptive_mutant_drop(){branch("drop-bulk-cache")}
#[test] #[ignore] fn adaptive_mutant_strict(){branch("strict-threshold")}
#[test] #[ignore] fn adaptive_mutant_missing(){missing("skip-version")}

fn population(n:usize,i:usize,kind:&str)->usize{
 match kind{
  "bursts"=>if i%10==0{n}else if i%3==0{1}else{0},
  "alternating"=>if i%2==0{n}else{1},
  "ramp"=>{let pct=[0,1,5,10,11,20,50,100,25,0][i%10];n*pct/100},
  "dense"=>n,
  _=>unreachable!()
 }
}
fn step_write(s:&mut Store,n:usize,i:usize,count:usize){
 let tx=s.db.transaction_with_behavior(TransactionBehavior::Immediate).unwrap();
 for j in 0..count{
  let meter=(i+j)%n;
  tx.execute("INSERT INTO usage_events VALUES (?1,NULL,?2,1,?3,'synthetic')",
   params![format!("mixed-{i}-{j}"),format!("m{meter:04}"),T+i as i64]).unwrap();
 }
 tx.commit().unwrap();
}
fn mixed_run(n:usize,kind:&str,arm:&str,verify:bool)->(f64,f64,usize,usize,Value){
 let (_dir,mut s)=fixture(n,15);index(&s,true);
 s.db.execute_batch("CREATE INDEX exp_claims_meter ON claims(meter_id,job_id);").unwrap();
 if arm!="bulk"{install(&s,"");}
 let t=Instant::now();let c=cpu();let mut out=vec![];let mut calc=0;let mut bulks=0;
 if arm=="adaptive"{
  let mut d=Adaptive::new(&mut s,"");
  for i in 0..30{
   let count=population(n,i,kind);step_write(d.store,n,i,count);
   let at=T+i as i64;let(v,k,p)=d.read(at).unwrap();out=v;calc+=k;bulks+=usize::from(p==PathKind::Bulk);
   if verify{
    assert_eq!(serde_json::to_value(&out).unwrap(),serde_json::to_value(bulk(d.store,at,BULK).unwrap()).unwrap());
    let full=i==0||count*10>n;
    assert_eq!((k,p),if full{(n,PathKind::Bulk)}else{(count,PathKind::Sparse)});
   }
  }
 }else if arm=="affected"{
  let mut d=Diagnostic::new(&mut s,"");
  for i in 0..30{
   let count=population(n,i,kind);step_write(d.store,n,i,count);
   let(v,k)=d.read(T+i as i64).unwrap();out=v;calc+=k;
   if verify{assert_eq!(serde_json::to_value(&out).unwrap(),serde_json::to_value(bulk(d.store,T+i as i64,BULK).unwrap()).unwrap());assert_eq!(k,if i==0{n}else{count});}
  }
 }else{
  for i in 0..30{
   step_write(&mut s,n,i,population(n,i,kind));out=bulk(&mut s,T+i as i64,BULK).unwrap();calc+=n;bulks+=1;
  }
 }
 let cm=cpu()-c;let w=t.elapsed().as_secs_f64()*1000.0;
 (w,cm,calc,bulks,serde_json::to_value(out).unwrap())
}
#[test] #[ignore] fn adaptive_bench(){
 println!("SQLITE,{}",rusqlite::version());
 let arms=["bulk","bulk-triggers","affected","adaptive"];
 for n in [3,30,300]{
  for kind in ["bursts","alternating","ramp","dense"]{
   let(_,_,_,_,expected)=mixed_run(n,kind,"adaptive",true);
   assert_eq!(mixed_run(n,kind,"affected",true).4,expected);
   for rep in 0..7{
    for k in 0..4{
     let arm=arms[(rep+k)%4];let(w,c,calc,bulks,v)=mixed_run(n,kind,arm,false);
     assert_eq!(v,expected);
     println!("MIXED,{n},{kind},{rep},{arm},{w:.6},{c:.6},{calc},{bulks}");
    }
   }
  }
 }
}
