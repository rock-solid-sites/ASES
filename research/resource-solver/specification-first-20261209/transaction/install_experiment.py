from pathlib import Path
import shutil
import sys
root=Path(sys.argv[1])
evidence=Path(__file__).resolve().parent
src=root/"resource-control"/"src"
p=src/"lib.rs"
s=p.read_text()
def edit(old,new):
    global s
    assert s.count(old)==1,(old,s.count(old))
    s=s.replace(old,new)
edit("pub mod local;","pub mod local;\n#[cfg(test)] mod composed_experiment;")
edit("        store.init_catalog()?;","        store.init_catalog()?;\n        #[cfg(test)] composed_experiment::init(&store)?;")
edit("    fn validate_proposal(tx: &Transaction<'_>, p: &Proposal, at: i64) -> Result<i64> {",
     "    fn validate_proposal(tx: &Transaction<'_>, p: &Proposal, at: i64) -> Result<i64> {\n        #[cfg(test)] if composed_experiment::applies(tx,&p.job_id)? {return composed_experiment::validate(tx,p,at,false);}")
edit('        if !Self::env(&tx,&p.environment_id)?.fresh(at) {',
     '        #[cfg(test)] if composed_experiment::applies(&tx,&p.job_id)? {composed_experiment::validate(&tx,&p,at,true)?;}\n        if !Self::env(&tx,&p.environment_id)?.fresh(at) {')
edit('        let (state,ack,version,prior,proposal)=row.ok_or_else(||Error::Invalid("unknown job".into()))?;',
     '        let (state,ack,version,prior,proposal)=row.ok_or_else(||Error::Invalid("unknown job".into()))?;\n        #[cfg(test)] if composed_experiment::applies(&tx,job)? {return Err(Error::Invalid("experimental job cannot dispatch native effects".into()));}')
old='''        Self::validate_launch_current(&tx,&p,version,at)?;
        tx.execute("UPDATE jobs SET state='RUNNING',launch_id=?2 WHERE id=?1",params![job,launch_id])?;'''
new='''        #[cfg(test)]
        if composed_experiment::applies(&tx,job)? {
            let current:i64=tx.query_row("SELECT value FROM meta WHERE key='catalog_version'",[],|r|r.get(0))?;
            if current!=version {return Err(Error::Conflict("launch catalog revision stale".into()));}
            composed_experiment::validate(&tx,&p,at,true)?;
        } else {Self::validate_launch_current(&tx,&p,version,at)?;}
        #[cfg(not(test))] Self::validate_launch_current(&tx,&p,version,at)?;
        tx.execute("UPDATE jobs SET state='RUNNING',launch_id=?2 WHERE id=?1",params![job,launch_id])?;'''
edit(old,new)
p.write_text(s)
shutil.copyfile(evidence/"composed_experiment.rs",src/"composed_experiment.rs")
shutil.copyfile(evidence.parent/"haskell"/"evidence"/"extended.sql",src/"composed-generated.sql")
