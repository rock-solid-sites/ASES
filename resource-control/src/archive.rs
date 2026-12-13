//! Recoverable *local* compressed session evidence.
//! Successful local read-back does not establish offsite durability.
use crate::{now, Error, Result, Store};
use flate2::{read::GzDecoder, write::GzEncoder, Compression};
use rusqlite::{params, TransactionBehavior};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::fs::{self, File, OpenOptions};
use std::io::{BufRead, BufReader, BufWriter, Read, Write};
use std::path::Path;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ArchiveManifest {
    pub job_id: String,
    pub path: String,
    pub sha256: String,
    pub compressed_bytes: u64,
    pub records: usize,
    pub verified_at: i64,
    pub local_recovery_verified: bool,
    pub offsite_recovery_verified: bool,
}

fn digest_file(path: &Path) -> Result<(String,u64)> {
    let mut f=File::open(path)?;
    let mut hasher=Sha256::new();
    let mut buf=[0u8;64*1024];
    let mut size=0u64;
    loop {
        let n=f.read(&mut buf)?;
        if n==0 {break;}
        size+=n as u64;
        hasher.update(&buf[..n]);
    }
    Ok((format!("{:x}",hasher.finalize()),size))
}
pub fn verify_archive(path: &Path,expected_sha:&str,expected_records:usize) -> Result<usize> {
    let (got,_) = digest_file(path)?;
    if got!=expected_sha {return Err(Error::Conflict("archive digest mismatch".into()));}
    let mut reader=BufReader::new(GzDecoder::new(File::open(path)?));
    let mut line=String::new();
    let mut count=0usize;
    loop {
        line.clear();
        let n=reader.read_line(&mut line)?;
        if n==0 {break;}
        let _:Value=serde_json::from_str(&line)?;
        count+=1;
    }
    if count!=expected_records {return Err(Error::Conflict("archive record count mismatch".into()));}
    Ok(count)
}
impl Store {
    /// Exports evidence for one job to a local gzip archive. Redaction/access control
    /// must happen at the call boundary before moving any artifact offsite.
    pub fn export_session(&mut self,job:&str,output:&Path) -> Result<ArchiveManifest> {
        let state=self.job(job)?;
        let events=self.event_log(Some(job))?;
        let mut records=vec![json!({"type":"job","value":state})];
        for event in events { records.push(json!({"type":"event","value":event})); }
        let mut stmt=self.db.prepare(
            "SELECT id,meter_id,amount,occurred_at,source FROM usage_events WHERE job_id=?1 ORDER BY occurred_at,id")?;
        let usage:Vec<Value>=stmt.query_map([job],|r|{
            Ok(json!({"id":r.get::<_,String>(0)?,"meter":r.get::<_,String>(1)?,
              "amount":r.get::<_,i64>(2)?,"at":r.get::<_,i64>(3)?,"source":r.get::<_,String>(4)?}))
        })?.collect::<rusqlite::Result<_>>()?;
        drop(stmt);
        for value in usage {records.push(json!({"type":"usage","value":value}));}

        let parent=output.parent().ok_or_else(||Error::Invalid("archive needs parent directory".into()))?;
        fs::create_dir_all(parent)?;
        if output.exists() {return Err(Error::Conflict("archive destination exists; never overwrite original evidence".into()));}
        let temp=output.with_extension(format!("partial-{}",std::process::id()));
        let result=(||->Result<()>{
            let file=OpenOptions::new().write(true).create_new(true).open(&temp)?;
            let writer=BufWriter::new(file);
            let mut encoder=GzEncoder::new(writer,Compression::default());
            for record in &records {
                serde_json::to_writer(&mut encoder,record)?;
                encoder.write_all(b"\n")?;
            }
            let mut writer=encoder.finish()?;
            writer.flush()?;
            writer.get_ref().sync_all()?;
            fs::rename(&temp,output)?;
            if let Ok(dir)=File::open(parent) {let _=dir.sync_all();}
            Ok(())
        })();
        if result.is_err() {let _=fs::remove_file(&temp);}
        result?;
        let (sha,size)=digest_file(output)?;
        verify_archive(output,&sha,records.len())?;
        let manifest=ArchiveManifest{
            job_id:job.into(),path:output.to_string_lossy().to_string(),
            sha256:sha,compressed_bytes:size,records:records.len(),
            verified_at:now(),local_recovery_verified:true,offsite_recovery_verified:false
        };
        // Add to the archive index *after* the archive exists and read-back succeeded.
        self.db.execute("INSERT INTO archives(id,path,sha256,bytes,verified,scope,exported_at)
            VALUES (?1,?2,?3,?4,1,?5,?6)",
            params![format!("{job}:{}",manifest.sha256),manifest.path,manifest.sha256,
                    i64::try_from(size).map_err(|_|Error::Invalid("archive too large".into()))?,
                    job,manifest.verified_at])?;
        let manifest_path=output.with_extension("manifest.json");
        let manifest_json=serde_json::to_vec_pretty(&manifest)?;
        let mut sidecar=OpenOptions::new().write(true).create_new(true).open(&manifest_path)?;
        sidecar.write_all(&manifest_json)?;
        sidecar.sync_all()?;
        Ok(manifest)
    }

    /// Restore one verified local session into an initialized catalog. The
    /// archive is verified before any write, then all job, claim, event and
    /// usage rows are inserted in one SQLite transaction.
    pub fn restore_session(&mut self,path:&Path,expected_sha:&str,expected_records:usize)->Result<usize>{
        let count=verify_archive(path,expected_sha,expected_records)?;
        let mut reader=BufReader::new(GzDecoder::new(File::open(path)?));
        let mut line=String::new();
        let mut job:Option<Value>=None;
        let mut events=Vec::<Value>::new();
        let mut usage=Vec::<Value>::new();
        loop {
            line.clear();
            if reader.read_line(&mut line)?==0 {break;}
            let record:Value=serde_json::from_str(&line)?;
            let value=record.get("value").cloned().ok_or_else(||Error::Invalid("archive record lacks value".into()))?;
            match record.get("type").and_then(Value::as_str) {
                Some("job") if job.is_none()=>job=Some(value),
                Some("event")=>events.push(value),
                Some("usage")=>usage.push(value),
                _=>return Err(Error::Conflict("archive has duplicate or unsupported record".into())),
            }
        }
        let job=job.ok_or_else(||Error::Invalid("archive has no job record".into()))?;
        let job_id=job.get("job_id").and_then(Value::as_str).ok_or_else(||Error::Invalid("archive job ID missing".into()))?;
        let proposal:crate::Proposal=serde_json::from_value(job.get("proposal").cloned()
            .ok_or_else(||Error::Invalid("archive proposal missing".into()))?)?;
        if proposal.job_id!=job_id {return Err(Error::Conflict("archive job and proposal identities differ".into()));}
        let state=job.get("state").and_then(Value::as_str).ok_or_else(||Error::Invalid("archive job state missing".into()))?;
        if !["RESERVED","AUTHORIZED","LAUNCHING","RUNNING","CLOSED","EXPIRED"].contains(&state) {
            return Err(Error::Invalid("archive job state unsupported".into()));
        }
        let revision=job.get("catalog_version").and_then(Value::as_i64).ok_or_else(||Error::Invalid("archive catalog revision missing".into()))?;
        let expires=job.get("expires_at").and_then(Value::as_i64).ok_or_else(||Error::Invalid("archive expiry missing".into()))?;
        let ack=job.get("ack_id").and_then(Value::as_str);
        let launch=job.get("launch_id").and_then(Value::as_str);
        let outcome=job.get("outcome").and_then(Value::as_str);
        let created=events.iter().find(|e|e.get("kind").and_then(Value::as_str)==Some("RESERVED"))
            .and_then(|e|e.get("at")).and_then(Value::as_i64)
            .ok_or_else(||Error::Conflict("archive lacks reservation creation evidence".into()))?;
        let mut event_ids=std::collections::HashSet::new();
        for event in &events {
            if event.get("job_id").and_then(Value::as_str)!=Some(job_id) ||
               !event_ids.insert(event.get("event_id").and_then(Value::as_str).ok_or_else(||Error::Invalid("archive event ID missing".into()))?.to_string()) ||
               event.get("kind").and_then(Value::as_str).is_none() ||
               event.get("at").and_then(Value::as_i64).is_none() || event.get("payload").is_none() {
                return Err(Error::Conflict("archive event identity or payload is invalid".into()));
            }
        }
        let mut usage_ids=std::collections::HashSet::new();
        for row in &usage {
            if !usage_ids.insert(row.get("id").and_then(Value::as_str).ok_or_else(||Error::Invalid("archive usage ID missing".into()))?.to_string()) ||
               row.get("meter").and_then(Value::as_str).is_none() || row.get("amount").and_then(Value::as_i64).is_none_or(|n|n<=0) ||
               row.get("at").and_then(Value::as_i64).is_none() || row.get("source").and_then(Value::as_str).is_none() {
                return Err(Error::Conflict("archive usage record is invalid".into()));
            }
        }
        if events.len()+usage.len()+1!=count {return Err(Error::Conflict("archive record count does not match decoded rows".into()));}
        let tx=self.db.transaction_with_behavior(TransactionBehavior::Immediate)?;
        let exists:i64=tx.query_row("SELECT EXISTS(SELECT 1 FROM jobs WHERE id=?1)",[job_id],|r|r.get(0))?;
        if exists!=0 {return Err(Error::Conflict("restore destination already contains this job".into()));}
        let env_exists:i64=tx.query_row("SELECT EXISTS(SELECT 1 FROM environments WHERE id=?1)",[&proposal.environment_id],|r|r.get(0))?;
        if env_exists==0 {return Err(Error::Conflict("restore catalog lacks the archived environment".into()));}
        for claim in &proposal.claims {
            let meter_exists:i64=tx.query_row("SELECT EXISTS(SELECT 1 FROM meters WHERE id=?1)",[&claim.meter_id],|r|r.get(0))?;
            if meter_exists==0 {return Err(Error::Conflict("restore catalog lacks an archived meter".into()));}
        }
        tx.execute("INSERT INTO jobs(id,env,proposal,catalog_version,state,expires_at,ack_id,launch_id,outcome,created_at)
            VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9,?10)",
            params![job_id,proposal.environment_id,serde_json::to_string(&proposal)?,revision,state,expires,ack,launch,outcome,created])?;
        for claim in &proposal.claims {
            tx.execute("INSERT INTO claims(job_id,meter_id,amount) VALUES (?1,?2,?3)",
                params![job_id,claim.meter_id,i64::try_from(claim.amount).map_err(|_|Error::Invalid("archive claim exceeds SQLite range".into()))?])?;
        }
        for event in &events {
            tx.execute("INSERT INTO events(id,job_id,kind,at,payload) VALUES (?1,?2,?3,?4,?5)",
                params![event["event_id"].as_str().unwrap(),job_id,event["kind"].as_str().unwrap(),event["at"].as_i64().unwrap(),serde_json::to_string(&event["payload"])?])?;
        }
        for row in &usage {
            tx.execute("INSERT INTO usage_events(id,job_id,meter_id,amount,occurred_at,source) VALUES (?1,?2,?3,?4,?5,?6)",
                params![row["id"].as_str().unwrap(),job_id,row["meter"].as_str().unwrap(),row["amount"].as_i64().unwrap(),row["at"].as_i64().unwrap(),row["source"].as_str().unwrap()])?;
        }
        tx.commit()?;
        Ok(count)
    }
}
