// Read-only recovery of an already submitted public instrument request.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
const HERE=path.dirname(fileURLToPath(import.meta.url));
const REPO='rock-solid-sites/ASES', OWNER=282379644;
const WORKFLOW='.github/workflows/researcher-instrument-request.yml';
const TITLE='[rsrh-instrument-v1] public replay';
const hash=x=>createHash('sha256').update(x).digest('hex');
const sha=x=>typeof x==='string'&&/^[0-9a-f]{40}$/.test(x);
const digest=x=>typeof x==='string'&&/^[0-9a-f]{64}$/.test(x);
const id=x=>Number.isSafeInteger(x)&&x>0;
const need=(v,m)=>{if(!v)throw Error(m)};
function read(f,limit=2*1024*1024){
  need(fs.statSync(f).isFile()&&fs.statSync(f).size<=limit,'input exceeds bound');
  return fs.readFileSync(f,'utf8');
}
const json=f=>JSON.parse(read(f));
function git(root,...a){return execFileSync('git',['--no-replace-objects','-C',root,...a],{timeout:10000,maxBuffer:2*1024*1024,env:{...process.env,GIT_NO_LAZY_FETCH:'1',GIT_TERMINAL_PROMPT:'0'}})}
const asText=x=>x.toString('utf8').trim();
function checkpoint(c,root){
  need(c.schema===1&&c.repository===REPO&&id(c.issueNumber)&&id(c.issueId)&&digest(c.requestSHA256),'invalid request checkpoint');
  need(sha(c.approvedHead)&&sha(c.workflowBlob)&&sha(c.adapterBlob),'missing independently selected code identity');
  need(c.runId===null||id(c.runId),'invalid run handle');
  need(c.jobId===null||(id(c.jobId)&&id(c.runId)),'invalid job handle');
  need(c.retained===null||(sha(c.retained.commit)&&sha(c.retained.blob)&&digest(c.retained.receiptSHA256)&&c.retained.path==='tools/researcher-harness/qualification/receipts/issue-'+c.issueNumber+'.txt'&&id(c.jobId)),'invalid retained receipt pointer');
  // Confirm the approved code, independently of any claims in a result.
  need(asText(git(root,'rev-parse',c.approvedHead+':'+WORKFLOW))===c.workflowBlob,'workflow checkpoint differs');
  need(asText(git(root,'rev-parse',c.approvedHead+':tools/researcher-harness/instrument.mjs'))===c.adapterBlob,'adapter checkpoint differs');
  need(asText(git(root,'hash-object',path.join(HERE,'instrument.mjs')))===c.adapterBlob,'local verifier is not approved adapter');
}
const state=(c,status,reason,extra={})=>({schema:1,issueNumber:c.issueNumber,runId:c.runId,jobId:c.jobId,state:status,reason,dispatch:false,...extra});
function matchIssue(c,i){
  need(i.id===c.issueId&&i.number===c.issueNumber&&i.user?.id===OWNER&&i.title===TITLE&&hash(i.body)===c.requestSHA256,'issue differs from checkpoint');
}
function completeList(x,key){
  need(Array.isArray(x?.[key])&&Number.isSafeInteger(x.total_count)&&x.total_count===x[key].length,'incomplete provider list');
  need(new Set(x[key].map(y=>y.id)).size===x[key].length,'duplicate provider identity');
}
export function selectRun(c,listing){
  completeList(listing,'workflow_runs');
  const found=listing.workflow_runs.filter(r=>r.path===WORKFLOW&&r.display_title==='RSRH public replay / issue #'+c.issueNumber);
  if(!found.length)return null;
  need(found.length===1,'ambiguous run identity');
  const r=found[0];
  need(id(r.id)&&r.repository?.full_name===REPO&&r.event==='issues'&&r.actor?.id===OWNER&&r.head_branch==='main'&&r.head_sha===c.approvedHead&&r.run_attempt===1,'run differs from approved request route');
  need(c.runId===null||r.id===c.runId,'run handle changed');
  return r;
}
function retained(c,root){
  if(!c.retained)return null;
  const p=c.retained;
  need(asText(git(root,'rev-parse',p.commit+':'+p.path))===p.blob,'retained Git identity mismatch');
  const raw=git(root,'show',p.commit+':'+p.path);
  need(raw.length<=65536,'retained receipt exceeds cap');
  return raw.toString('utf8');
}
export function recover(c,i,listing,jobs,log,root){
  checkpoint(c,root);matchIssue(c,i);
  if(!listing)return state(c,'unknown','run collection unavailable');
  const r=selectRun(c,listing);
  if(!r)return state(c,'unknown','no matching run in supplied complete listing; do not redispatch');
  const handle={runId:r.id};
  if(r.status!=='completed')return state(c,'running-or-unsettled','provider has not reported terminal execution',handle);
  if(r.conclusion!=='success')return state(c,'terminal-not-checked','provider reports '+r.conclusion+'; no result accepted',handle);
  if(!jobs)return state(c,'awaiting-collection','job metadata unavailable',handle);
  completeList(jobs,'jobs');
  const matches=jobs.jobs.filter(j=>j.name==='instrument');
  need(matches.length===1,'missing or ambiguous instrument job');
  const j=matches[0];
  need(j.run_id===r.id&&id(j.id)&&(c.jobId===null||c.jobId===j.id),'job identity mismatch');
  const ids={...handle,jobId:j.id};
  if(j.status!=='completed'||j.conclusion!=='success')return state(c,'terminal-not-checked','instrument job not verified successful',ids);
  // A supplied but corrupt live log must fail, not silently fall back.
  const origin=log===null?'retained-git':'provider-log';
  const evidence=log===null?retained(c,root):log;
  if(evidence===null)return state(c,'awaiting-collection','no available result evidence',ids);
  const temp=fs.mkdtempSync(path.join(os.tmpdir(),'rsrh-recover-'));
  try{
    for(const [n,o] of [['issue',i],['run',r],['job',j]])fs.writeFileSync(path.join(temp,n+'.json'),JSON.stringify(o),{mode:0o600});
    fs.writeFileSync(path.join(temp,'log'),evidence,{mode:0o600});
    const v=JSON.parse(execFileSync(process.execPath,[path.join(HERE,'instrument.mjs'),'verify',...['issue.json','run.json','job.json','log'].map(n=>path.join(temp,n))],{encoding:'utf8',timeout:10000,maxBuffer:65536}));
    need(v.outcome==='known-replay-checked'&&v.request===c.issueNumber&&v.run===r.id&&v.job===j.id&&digest(v.receiptSHA256),'invalid verifier result');
    if(c.retained)need(v.receiptSHA256===c.retained.receiptSHA256,'receipt differs from retained checkpoint');
    return state(c,'checked','exact known replay recovered; no new execution',{...ids,origin,receiptSHA256:v.receiptSHA256,operations:v.operations});
  }finally{fs.rmSync(temp,{recursive:true,force:true})}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  try{
    const [c,i,r,j,l,root]=process.argv.slice(2);
    need(root,'usage: recovery.mjs CHECKPOINT ISSUE RUNS|- JOBS|- LOG|- REPO_ROOT');
    console.log(JSON.stringify(recover(json(c),json(i),r==='-'?null:json(r),j==='-'?null:json(j),l==='-'?null:read(l),root),null,2));
  }catch(e){console.error('RSRH_RECOVERY_BLOCKED: '+e.message);process.exitCode=2}
}
