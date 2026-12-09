from pathlib import Path
import shutil
import sys
src=Path(sys.argv[1])/"resource-control"/"src"
evidence=Path(__file__).resolve().parent
p=src/"lib.rs"
s=p.read_text()
def edit(old,new):
    global s
    assert s.count(old)==1,(old,s.count(old))
    s=s.replace(old,new)
# Factor existing ledger insertion; retain validation and transaction ownership.
a=s.index("        let prior:Option<(Option<String>,String,i64,i64,String)>",s.index("    pub fn observe_usage"))
b=s.index("    pub fn provider_report",a)
body=s[a:b]
assert body.count('tx.commit()?;')==2
body=body.replace('tx.commit()?;return Ok("USAGE_REPLAY".into());','return Ok("USAGE_REPLAY".into());')
body=body.replace('        tx.commit()?;\n','').replace('Self::log(&tx,','Self::log(tx,')
s=s[:a]+'''        let result=Self::record_usage_tx(&tx,id,job,meter,n,at,source)?;
        tx.commit()?;
        Ok(result)
    }
    fn record_usage_tx(tx:&Transaction<'_>,id:&str,job:Option<&str>,meter:&str,n:i64,at:i64,source:&str)->Result<String>{
'''+body+s[b:]
edit('        let selected_meter=Self::meter(&tx,meter)?;\n        if let Some(job)=job {',
     '        let selected_meter=Self::meter(&tx,meter)?;\n        if let Some(job)=job {\n            #[cfg(test)] if composed_experiment::applies(&tx,job)? {return Err(Error::Invalid("composed receipt requires scoped correlation".into()));}')
# Scope and view within a single transaction using the unchanged projection.
a=s.index("    pub fn job(&self,id:&str)->Result<Value>{")
b=s.index("    /// Build a compact",a)
part=s[a:b]
assert part.count("self.db")==2
part=part.replace('    pub fn job(&self,id:&str)->Result<Value>{','''    pub fn job(&self,id:&str)->Result<Value>{
        Self::job_on(&self.db,id)
    }
    fn job_on(db:&Connection,id:&str)->Result<Value>{''',1)
part=part.replace('=self.db.query_row','=db.query_row').replace('=self.db.prepare','=db.prepare')
s=s[:a]+part+s[b:]
a=s.index("    pub fn event_log(&self,job:Option<&str>)->Result<Vec<Value>>{")
b=s.index("\n    }",a)+len("\n    }")
part=s[a:b]
assert part.count("self.db")==1
part=part.replace('    pub fn event_log(&self,job:Option<&str>)->Result<Vec<Value>>{','''    pub fn event_log(&self,job:Option<&str>)->Result<Vec<Value>>{
        Self::events_on(&self.db,job)
    }
    fn events_on(db:&Connection,job:Option<&str>)->Result<Vec<Value>>{''',1)
part=part.replace('self.db.prepare','db.prepare')
s=s[:a]+part+s[b:]
# Persist exact mock attempt bindings in the same launch transaction.
edit('''                  json!({"launch_id":launch_id,"external_provider_launch":false}))?;
        tx.commit()?;''',
     '''                  json!({"launch_id":launch_id,"external_provider_launch":false}))?;
        #[cfg(test)] if composed_experiment::applies(&tx,job)? {composed_experiment::capture_attempt(&tx,&p,launch_id,at)?;}
        tx.commit()?;''')
p.write_text(s)
p=src/"composed_experiment.rs"
s=p.read_text()
assert s.endswith("}\n")
s=s[:-2]+' include!("scope_tests.rs");\n}\n'
s+='''#[path="scope_experiment.rs"] mod scope_experiment;
pub(super) fn capture_attempt(tx:&Transaction<'_>,p:&Proposal,attempt:&str,at:i64)->Result<()>{
    scope_experiment::bind_attempt(tx,p,attempt,at)
}
'''
p.write_text(s)
for name in ("scope_experiment.rs","scope_tests.rs"):
    shutil.copyfile(evidence/name,src/name)
