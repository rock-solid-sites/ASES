// Read-only candidate-specific decision extension; no inference, installation or dispatch.
import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const need=(v,m)=>{if(!v)throw Error(m)};
const sha=s=>typeof s==='string'&&/^[a-f0-9]{40}$/.test(s);
const hash=x=>createHash('sha256').update(x).digest('hex');
const env={...process.env,GIT_NO_LAZY_FETCH:'1',GIT_TERMINAL_PROMPT:'0',GIT_OPTIONAL_LOCKS:'0'};
function proc(exe,args){const p=spawnSync(exe,args,{env,timeout:5000,maxBuffer:512*1024});need(!p.error&&p.status===0,'failed '+exe+' '+args[0]+': '+(p.stderr?.toString().slice(0,200)||p.error?.message||p.status));return p.stdout}
function git(root,...a){return proc('git',['--no-replace-objects','-C',root,...a])}
function read(file,cap){const st=fs.statSync(file);need(st.isFile()&&st.size<=cap,'file size bound');return fs.readFileSync(file)}
function exact(root,x){
 need(sha(x.revision)&&sha(x.blob)&&typeof x.path==='string'&&/^(docs|skills|tools)\/[A-Za-z0-9_. /-]+$/.test(x.path)&&!x.path.split('/').includes('..'),'invalid source identity');
 need(git(root,'cat-file','-t',x.revision).toString().trim()==='commit','missing source commit');
 const row=git(root,'ls-tree','-z',x.revision,'--',':(literal)'+x.path).toString();
 need(row==='100644 blob '+x.blob+'\t'+x.path+'\0'||row==='100755 blob '+x.blob+'\t'+x.path+'\0','blob/path mismatch: '+x.path);
 const n=Number(git(root,'cat-file','-s',x.blob));need(Number.isInteger(n)&&n>0&&n<=256*1024,'source cap');
 return git(root,'cat-file','blob',x.blob).toString('utf8');
}
function validate(p,root){
 need(p.schema===1&&p.kind==='decision-extension'&&p.repository==='rock-solid-sites/ASES'&&sha(p.researchRevision)&&sha(p.comparisonRevision),'invalid packet');
 need(p.researchStatus&&p.scope&&p.question&&p.firstComparison&&p.outcome&&p.destination?.authority&&p.acceptance?.length,'missing scope');
 need(Array.isArray(p.sources)&&p.sources.length>=1&&p.sources.length<=12,'source count');
 let total=0;
 for(const x of p.sources){need(x.revision===p.researchRevision&&['scoped-deduction','prospective'].includes(x.use)&&x.limit,'invalid disposition');
  const s=exact(root,x).split('\n');need(Number.isInteger(x.first)&&Number.isInteger(x.last)&&x.first>0&&x.last>=x.first&&x.last<=s.length&&x.last-x.first<80,'invalid range');
  const t=s.slice(x.first-1,x.last).join('\n');need(t===x.text,'excerpt mismatch');const n=Buffer.byteLength(t);need(n<=8192,'excerpt bound');total+=n;
 }
 need(total<=32768,'total evidence cap');
 const prior=JSON.parse(exact(root,p.continuity));need(prior.Preparation==='coordinator-review-recorded'&&prior.Execution==='not-authorized-by-console','invalid prior context');
 need(Array.isArray(p.governing)&&p.governing.length>=1&&p.governing.length<=12,'governing count');
 for(const x of p.governing){need(x.revision===p.comparisonRevision,'governing baseline mismatch');exact(root,x)}
 need(Array.isArray(p.primarySources)&&p.primarySources.length>=1&&p.primarySources.length<=12,'primary source count');
 const ids=new Set();
 for(const x of p.primarySources){need(typeof x.id==='string'&&!ids.has(x.id)&&/^https:\/\//.test(x.url)&&x.title&&x.revision&&x.locator&&x.retrieval&&x.facts?.length&&x.limits,'invalid source receipt');ids.add(x.id)}
 need(Array.isArray(p.candidates)&&p.candidates.length>=2&&p.candidates.length<=8&&new Set(p.candidates.map(x=>x.id)).size===p.candidates.length,'candidate count/identity');
 for(const x of p.candidates)need(x.mechanism&&x.premises?.length&&x.counterexamples?.length&&x.open,'incomplete candidate');
 return {researchRevision:p.researchRevision,researchStatus:p.researchStatus,comparisonRevision:p.comparisonRevision,excerpts:p.sources.length,excerptBytes:total,governing:p.governing.length,primarySourceReceipts:p.primarySources.length,candidates:p.candidates.length};
}
function checkRuns(r,j){need(Number.isSafeInteger(r?.total_count)&&Array.isArray(r.workflow_runs)&&r.total_count===r.workflow_runs.length&&new Set(r.workflow_runs.map(x=>x.id)).size===r.total_count,'incomplete run listing');need(Number.isSafeInteger(j?.total_count)&&Array.isArray(j.jobs)&&j.total_count===j.jobs.length&&new Set(j.jobs.map(x=>x.id)).size===j.total_count,'incomplete jobs listing');const a=r.workflow_runs.filter(x=>x.id===46363158710&&x.event==='issues'&&x.head_sha==='13db5dcad675ca7ff768676e1a0209aa73f93dd6'&&x.path==='.github/workflows/researcher-instrument-request.yml');need(a.length===1&&j.jobs.some(x=>x.id===141662696328&&x.run_id===a[0].id),'wrong retained handle');return 'collection-shape-and-known-handles-checked'}
function paths(name){return (process.env.PATH||'').split(path.delimiter).filter(Boolean).map(p=>path.join(p,name)).filter(p=>{try{fs.accessSync(p,fs.constants.X_OK);return fs.statSync(p).isFile()}catch{return false}}).slice(0,8)}
try{
 const [command,root,file,...extra]=process.argv.slice(2);need(['check','test'].includes(command)&&root&&file&&(extra.length===0||extra.length===2),'usage: decision.mjs check|test ROOT PACKET [RUNS_JSON JOBS_JSON]');
 const raw=read(file,128*1024),p=JSON.parse(raw);
 const gitVersion=proc('git',['--version']).toString().trim();need(/^git version \d+\.\d+/.test(gitVersion),'not Git executable');
 need(Number(process.versions.node.split('.')[0])>=18,'Node >=18 required');
 const result=validate(p,root);
 if(command==='test'){
  const tests=[q=>q.sources[0].text+='x',q=>q.sources[0].blob='0'.repeat(40),q=>q.sources[0].revision='0'.repeat(40),q=>q.governing[0].blob='0'.repeat(40),q=>q.continuity.blob='0'.repeat(40),q=>q.primarySources[0].locator='',q=>q.candidates[0].counterexamples=[],q=>q.sources[0].use='governing'];
  for(const change of tests){const q=structuredClone(p);change(q);let rejected=false;try{validate(q,root)}catch{rejected=true}need(rejected,'invalid packet accepted')}
  let rejected=false;try{checkRuns({workflow_runs:[]},{jobs:[]})}catch{rejected=true}need(rejected,'normalized list accepted');
  console.log('RSRH_DECISION_CONTROLS '+(tests.length+1)+' passed');
 }
 const collection=extra.length===2?checkRuns(JSON.parse(read(extra[0],512*1024)),JSON.parse(read(extra[1],512*1024))):'not-checked-in-this-workspace';
 const readiness={node:{path:process.execPath,version:process.version},git:{paths:paths('git'),version:gitVersion},checkout:git(root,'rev-parse','HEAD').toString().trim(),optionalPaths:Object.fromEntries(['go','lean','z3','cvc5','gh'].map(x=>[x,{paths:paths(x),identity:'not-probed; not required by this decision'}])),collection,publication:'requires actual receiving-session owner connector access check; no write attempted'};
 console.log('RSRH_DECISION '+JSON.stringify({state:'decision-material-checked',execution:'not-authorized-by-console',packetSHA256:hash(raw),...result,readiness,limits:'Mechanical source identity and receipt structure only; primary facts coordinator-transcribed, no automatic external verification or experimental admission.'}));
}catch(e){console.error('RSRH_DECISION_BLOCKED: '+e.message);process.exitCode=2}
