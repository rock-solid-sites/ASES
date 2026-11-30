// Bounded public replay transport; no arbitrary input, command, or model execution.
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { execFileSync, spawnSync } from 'node:child_process';

const REPO='rock-solid-sites/ASES', OWNER=282379644;
const TITLE='[rsrh-instrument-v1] public replay';
const REV='12d010eab53142550415a097fbe63cef17178ea4';
const WRAPPER='6fdb451997693f1bf0f70db81f83b9d10710b7cb';
const ROOT='docs/research/kernel-0/';
const AX='Kernel0.Substrate.StaticTransitionGraph.';
const LEAN=[
  "'"+AX+"transferMaintainsSingleSelection' depends on axioms: [propext, Quot.sound]",
  "'"+AX+"matchingEdgeFromSelectedNode' does not depend on any axioms",
  "'"+AX+"uniqueEdge' depends on axioms: [propext]",
  "'"+AX+"everyOfferHasExactEdge' does not depend on any axioms"
].join('\n')+'\n';
const SMT='unsat\n'.repeat(6)+'sat\n'.repeat(2);
const CATALOG={
  'lean-static':{tool:'lean',path:ROOT+'substrate-reduction/proofs/StaticTransitionGraph.lean',blob:'99b47e5150da2b268ca43b3126df3e3d6db0ac04',sha256:'ef265df1f1a44b3e95dfeed6fcd054a2d630e587e86f7ecfc4dc3e8c84a82cbc',version:'Lean (version 4.19.0, x86_64-unknown-linux-gnu, commit 6caaee842e94, Release)',seconds:120,expected:LEAN},
  'z3-induction':{tool:'z3',path:ROOT+'abortable_induction.smt2',blob:'0c2e1dfcd07605751b09bd1dc0ced403530dd99a',sha256:'8c94002489d73cdb0dc742fe79f1345f14007985855b02888bbd8da81ea19685',version:'Z3 version 4.8.12 - 64 bit',seconds:60,expected:SMT},
  'cvc5-membership':{tool:'cvc5',path:ROOT+'abortable_membership.smt2',blob:'38becb37adba84803c22739ee7629ddd731daf11',sha256:'283f33190251acfb6c7b7d17df48df4ef96493376b1c5dbae52764a5aba52a06',version:'This is cvc5 version 1.1.2',seconds:60,expected:SMT}
};
const hash=x=>createHash('sha256').update(x).digest('hex');
const need=(ok,msg)=>{if(!ok)throw Error(msg)};
const sha=x=>typeof x==='string'&&/^[0-9a-f]{40}$/.test(x);
function request(ids){
  need(ids.length>=1&&ids.length<=3&&new Set(ids).size===ids.length&&ids.every(id=>Object.hasOwn(CATALOG,id)),'unsupported operation selection');
  return {schema:1,repository:REPO,sourceRevision:REV,wrapperBlob:WRAPPER,operations:ids.map(id=>({id,...CATALOG[id],expected:undefined,expectedSHA256:hash(CATALOG[id].expected)}))};
}
function body(ids){return JSON.stringify(request(ids))}
function read(file,cap=512*1024){const stat=fs.statSync(file);need(stat.isFile()&&stat.size<=cap,'input cap');return fs.readFileSync(file,'utf8')}
function parseBody(text){
  need(typeof text==='string'&&Buffer.byteLength(text)<=8192,'invalid request size');
  const obj=JSON.parse(text);
  need(Array.isArray(obj.operations),'operations missing');
  const ids=obj.operations.map(x=>x.id);
  need(text===body(ids),'request differs from qualified catalog');
  return ids;
}
function event(e){
  need(e.action==='opened'&&e.repository.full_name===REPO&&e.repository.private===false,'invalid repository or event');
  need(e.sender.id===OWNER&&e.issue.user.id===OWNER&&e.issue.title===TITLE,'unauthorized request');
  need(Number.isSafeInteger(e.issue.id)&&Number.isSafeInteger(e.issue.number)&&e.issue.number>0,'invalid issue identity');
  return parseBody(e.issue.body);
}
function git(root,...args){return execFileSync('git',['-C',root,...args],{encoding:'utf8',timeout:10000}).trim()}
function assess(r,op){
  need(r.version.split('\n')[0]===op.version,'tool version mismatch');
  need(r.inputSHA256===op.sha256&&r.inputBlob===op.blob,'input identity mismatch');
  const t=r.wrapperReceipt;
  need(t.schema==='1'&&t.tool===op.tool&&t.input_sha256===op.sha256&&t.wall_limit_seconds===String(op.seconds),'wrapper receipt mismatch');
  need(t.version_sha256===hash(r.version)&&t.stdout_sha256===hash(r.stdout)&&t.stderr_sha256===hash(r.stderr),'receipt log hashes mismatch');
  need(r.exit===0&&t.exit==='0'&&t.status==='process-ok'&&t.semantic_outcome==='not-qualified','process not successful');
  need(r.stderr===''&&r.stdout===op.expected,'unexpected output or diagnostics');
}
function execute(e,checkout,source,out){
  const ids=event(e);
  need(process.env.GITHUB_RUN_ATTEMPT==='1','automatic re-execution forbidden; submit a new request if needed');
  need(git(source,'rev-parse','HEAD')===REV,'research revision mismatch');
  const wrapper=path.resolve(checkout,'tools/researcher-harness/harness.sh');
  need(git(checkout,'hash-object',wrapper)===WRAPPER,'wrapper version mismatch');
  const head=git(checkout,'rev-parse','HEAD');
  need(head===process.env.GITHUB_SHA&&sha(head),'workflow checkout mismatch');
  fs.mkdirSync(out,{mode:0o700});
  const results=[];
  for(const id of ids){
    const op=CATALOG[id], input=path.resolve(source,op.path), dest=path.join(out,id);
    need(git(source,'hash-object',input)===op.blob&&hash(fs.readFileSync(input))===op.sha256,'source mismatch');
    const p=spawnSync('bash',[wrapper,'run',op.tool,input,dest,String(op.seconds)],{encoding:'utf8',timeout:(op.seconds+20)*1000,maxBuffer:65536});
    need(!p.error&&Number.isInteger(p.status),'wrapper failed to return');
    const logs=Object.fromEntries(['version','stdout','stderr'].map(k=>[k,read(path.join(dest,k+'.log'),16384)]));
    const wrapperReceipt=Object.fromEntries(read(path.join(dest,'receipt.tsv'),8192).trimEnd().split('\n').map(x=>x.split('\t')));
    const result={id,inputBlob:op.blob,inputSHA256:hash(fs.readFileSync(input)),exit:p.status,...logs,wrapperReceipt};
    // Preserve diagnostics before checking; not a successful-result marker.
    console.log('RSRH_CASE '+JSON.stringify(result));
    assess(result,op); results.push(result);
  }
  const payload={schema:1,repository:REPO,issueId:e.issue.id,issueNumber:e.issue.number,requestSHA256:hash(e.issue.body),sourceRevision:REV,wrapperBlob:WRAPPER,workflowSHA:head,runId:process.env.GITHUB_RUN_ID,attempt:1,results};
  console.log('RSRH_RESULT '+JSON.stringify({payload,receiptSHA256:hash(JSON.stringify(payload))}));
}
function verify(issue,run,job,log){
  need(issue.user.id===OWNER&&issue.title===TITLE,'request identity mismatch');
  const ids=parseBody(issue.body);
  need(run.event==='issues'&&run.status==='completed'&&run.conclusion==='success'&&run.actor.id===OWNER&&run.head_branch==='main'&&run.run_attempt===1&&run.path==='.github/workflows/researcher-instrument-request.yml','unsettled or wrong run');
  need(job.run_id===run.id&&job.name==='instrument'&&job.status==='completed'&&job.conclusion==='success','wrong or unsettled job');
  const markers=log.split(/\r?\n/).filter(x=>/^(?:\d{4}-\d\d-\d\dT\S+Z )?RSRH_RESULT /.test(x));
  need(markers.length===1,'missing or ambiguous result');
  const receipt=JSON.parse(markers[0].slice(markers[0].indexOf('RSRH_RESULT ')+12));
  const p=receipt.payload;
  need(receipt.receiptSHA256===hash(JSON.stringify(p)),'receipt digest mismatch');
  need(p.schema===1&&p.repository===REPO&&p.issueId===issue.id&&p.issueNumber===issue.number&&p.requestSHA256===hash(issue.body),'wrong request');
  need(p.sourceRevision===REV&&p.wrapperBlob===WRAPPER&&p.workflowSHA===run.head_sha&&p.runId===String(run.id)&&p.attempt===1,'execution identity mismatch');
  need(JSON.stringify(p.results.map(x=>x.id))===JSON.stringify(ids),'wrong operations');
  p.results.forEach(r=>assess(r,CATALOG[r.id]));
  return {request:issue.number,run:run.id,job:job.id,receiptSHA256:receipt.receiptSHA256,outcome:'known-replay-checked',operations:ids,limits:'exact frozen public inputs and expected outputs only; no general theorem or scientific acceptance'};
}
function selftest(){
  const e={action:'opened',repository:{full_name:REPO,private:false},sender:{id:OWNER},issue:{user:{id:OWNER},id:1,number:1,title:TITLE,body:body(['lean-static'])}};
  need(event(e)[0]==='lean-static','valid event rejected');
  const negatives=[
    x=>x.sender.id=0,x=>x.issue.user.id=0,x=>x.issue.title+='x',x=>x.repository.private=true,
    x=>x.issue.body+=' ',x=>x.issue.body=x.issue.body.replace(REV,'0'.repeat(40)),
    x=>x.issue.body=x.issue.body.replace('lean-static','shell'),
    x=>x.issue.body=x.issue.body.replace('120','600')
  ];
  for(const mutate of negatives){const x=structuredClone(e);mutate(x);let rejected=false;try{event(x)}catch{rejected=true}need(rejected,'negative request accepted')}
  console.log('RSRH_REQUEST_CONTROLS '+negatives.length+' passed');
}
try{
  const [cmd,...a]=process.argv.slice(2);
  if(cmd==='prepare') console.log(body(a));
  else if(cmd==='validate'){const ids=event(JSON.parse(read(process.env.GITHUB_EVENT_PATH)));fs.appendFileSync(process.env.GITHUB_OUTPUT,'lean='+ids.includes('lean-static')+'\nsmt='+ids.some(x=>x!=='lean-static')+'\n');console.log('RSRH_REQUEST_ACCEPTED '+ids.join(','))}
  else if(cmd==='execute')execute(JSON.parse(read(process.env.GITHUB_EVENT_PATH)),...a);
  else if(cmd==='verify'){need(a.length===4,'verify requires issue, run, job, log files');console.log(JSON.stringify(verify(...a.slice(0,3).map(f=>JSON.parse(read(f))),read(a[3],2*1024*1024)),null,2))}
  else if(cmd==='test')selftest();
  else throw Error('use prepare, validate, execute, verify or test');
}catch(e){console.error('RSRH_FAILURE: '+e.message);process.exitCode=2}
