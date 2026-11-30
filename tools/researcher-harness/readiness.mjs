// Machine readiness receipt for a trusted, already prepared decision workspace.
// No install, remote write, credential enumeration, inference or dispatch.
import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const need=(v,m)=>{if(!v)throw Error(m)};
const hash=x=>createHash('sha256').update(x).digest('hex');
const sha=x=>typeof x==='string'&&/^[a-f0-9]{40}$/.test(x);
const digest=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
const env={...process.env,GIT_NO_LAZY_FETCH:'1',GIT_TERMINAL_PROMPT:'0',GIT_OPTIONAL_LOCKS:'0'};
const stable=x=>JSON.stringify(x);
const read=(f,cap)=>{const s=fs.statSync(f);need(s.isFile()&&s.size<=cap,'invalid file or bound exceeded');return fs.readFileSync(f)};
function executable(n){for(const d of (process.env.PATH||'').split(path.delimiter)){if(!d)continue;try{const f=fs.realpathSync(path.join(d,n));fs.accessSync(f,fs.constants.X_OK);if(fs.statSync(f).isFile())return f}catch{}}throw Error('missing executable: '+n)}
function binary(f){const s=fs.statSync(f);need(s.isFile()&&s.size<=256*1024*1024,'binary size bound');return {path:f,sha256:hash(fs.readFileSync(f))}}
function call(f,a,root,ms=10000){const r=spawnSync(f,a,{cwd:root,env,timeout:ms,maxBuffer:128*1024});return {exit:r.status,signal:r.signal??null,error:r.error?.code??null,stdout:r.stdout?.toString('utf8')??'',stderr:r.stderr?.toString('utf8')??''}}
function ok(r){need(r.exit===0&&!r.error&&!r.signal,'required local command failed');return r.stdout.trim()}
function identity(root,packet,pin){
 need(sha(pin),'approved preparation commit required');
 const g=executable('git'),n=fs.realpathSync(process.execPath);
 const git=(...a)=>ok(call(g,['--no-replace-objects','-C',root,...a],root));
 const top=fs.realpathSync(git('rev-parse','--show-toplevel'));need(root===top,'not checkout root');
 need(git('cat-file','-t',pin)==='commit','approved commit absent');
 const rel=path.relative(root,packet);need(/^tools\/researcher-harness\/trials\/[A-Za-z0-9_-]+\/decision\.json$/.test(rel),'invalid packet location');
 const checker=path.join(root,'tools/researcher-harness/decision.mjs');
 for(const [p,f] of [[rel,packet],['tools/researcher-harness/decision.mjs',checker]]){
  need(fs.realpathSync(f)===f,'symlinked input');
  const b=git('rev-parse',pin+':'+p);need(sha(b)&&git('cat-file','-t',b)==='blob','missing approved blob');
  need(git('hash-object','--no-filters',f)===b,'approved content mismatch: '+p);
 }
 const status=git('status','--porcelain=v1','--untracked-files=normal');need(status==='','workspace not clean');
 const st=fs.statSync(root);
 const common=fs.realpathSync(path.resolve(root,git('rev-parse','--git-common-dir')));
 const gitVersion=ok(call(g,['--version'],root));need(/^git version \d+\.\d+/.test(gitVersion),'not actual Git');
 need(Number(process.versions.node.split('.')[0])>=18,'Node >=18 required');
 return {workspace:{root,device:String(st.dev),inode:String(st.ino),gitCommonDir:common,head:git('rev-parse','HEAD'),clean:true},approvedCommit:pin,packet:{path:rel,sha256:hash(read(packet,128*1024))},checker:{path:'tools/researcher-harness/decision.mjs',sha256:hash(read(checker,128*1024))},executables:{git:{...binary(g),version:gitVersion},node:{...binary(n),version:process.version}}};
}
function capture(root,packet,pin,inputs){
 const started=new Date().toISOString(),i=identity(root,packet,pin);
 const metadata=inputs.length?inputs.map(f=>({sha256:hash(read(f,512*1024))})):null;
 const start=process.hrtime.bigint();
 const result=call(process.execPath,[path.join(root,i.checker.path),'check',root,packet,...inputs],root,60000);
 const elapsedMs=Number(process.hrtime.bigint()-start)/1e6;
 let checked=null;
 const lines=result.stdout.split(/\r?\n/).filter(s=>s.startsWith('RSRH_DECISION '));
 if(lines.length===1){try{checked=JSON.parse(lines[0].slice('RSRH_DECISION '.length))}catch{}}
 const valid=result.exit===0&&!result.signal&&!result.error&&checked?.state==='decision-material-checked'&&checked.execution==='not-authorized-by-console'&&checked.packetSHA256===i.packet.sha256&&checked.readiness?.checkout===i.workspace.head&&checked.readiness?.git?.version===i.executables.git.version&&checked.readiness?.node?.version===i.executables.node.version&&checked.readiness?.collection===(metadata?'collection-shape-and-known-handles-checked':'not-checked-in-this-workspace');
 // Do not allow concurrent workspace mutation to turn a result into readiness.
 const unchanged=stable(identity(root,packet,pin))===stable(i);
 const receipt={schema:1,kind:'local-readiness',started,finished:new Date().toISOString(),elapsedMs,identity:i,metadata,check:result,disposition:valid&&unchanged?'local-check-passed':'blocked',limits:['Host and bytes observed by local process; not remote attestation.','Connector metadata inputs are supplied by caller; hashes and shape do not authenticate origin or prove current access.','Publication authority, model selection, allowance, physical/proof execution and receiving connector access are separate.','Private operational receipt: inspect for sensitive output before retention.']};
 return receipt;
}
function main(){
 const [cmd,rootArg,packetArg,pin,file,...extra]=process.argv.slice(2);
 need(['capture','verify'].includes(cmd)&&rootArg&&packetArg&&file,'usage: readiness.mjs capture ROOT PACKET APPROVED_COMMIT OUT [RUNS JOBS] | verify ROOT PACKET APPROVED_COMMIT RECEIPT EXPECTED_SHA256');
 const root=fs.realpathSync(rootArg),packet=path.resolve(root,packetArg);
 if(cmd==='capture'){
  need(extra.length===0||extra.length===2,'provide both REST files or neither');
  const out=path.resolve(file),parent=fs.realpathSync(path.dirname(out));
  need(parent!==root&&!parent.startsWith(root+path.sep),'receipt must be outside checkout');
  const r=capture(root,packet,pin,extra.map(x=>path.resolve(x)));
  const raw=Buffer.from(JSON.stringify(r,null,2)+'\n');need(raw.length<=128*1024,'receipt bound');
  fs.writeFileSync(out,raw,{flag:'wx',mode:0o600});
  console.log(JSON.stringify({receipt:out,sha256:hash(raw),disposition:r.disposition,elapsedMs:r.elapsedMs,execution:'not-authorized-by-console'}));
  if(r.disposition!=='local-check-passed')process.exitCode=2;
 }else{
  need(extra.length===1&&digest(extra[0]),'independently retained receipt digest required');
  const raw=read(file,128*1024);need(hash(raw)===extra[0],'receipt digest mismatch');
  const r=JSON.parse(raw);need(r.schema===1&&r.kind==='local-readiness'&&r.disposition==='local-check-passed'&&r.check?.exit===0,'receipt not passed');
  need(stable(identity(root,packet,pin))===stable(r.identity),'workspace/tool/packet identity changed');
  console.log(JSON.stringify({state:'local-readiness-reused',receiptSHA256:extra[0],execution:'not-authorized-by-console',connector:'reconfirm if required; not attested',checkReplayed:false}));
 }
}
try{main()}catch(e){console.error('RSRH_READINESS_BLOCKED: '+e.message);process.exitCode=2}
