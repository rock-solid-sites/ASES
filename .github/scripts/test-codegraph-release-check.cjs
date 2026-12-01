'use strict';
const assert = require('node:assert/strict');
const {test} = require('node:test');
const {compare,check,readApproved,validate} = require('./codegraph-release-check.cjs');
const approved = readApproved();
const expected = 'sha256:'+approved.sha256;
const changed = 'sha256:'+ (approved.sha256 === 'f'.repeat(64) ? 'e' : 'f').repeat(64);
const [major,minor,patch]=approved.version.split('.').map(BigInt);
const newer = 'v'+[major,minor,patch+1n].join('.');
const older = 'v0.0.0';
const release = (tag=approved.tag,digest=expected)=>({tag_name:tag,draft:false,prerelease:false,assets:[{name:approved.asset,digest}]});
function harness(upstream, existing=[],eventName='schedule') {
  const created=[],comments=[],logs=[];
  const github={rest:{repos:{getLatestRelease:async()=>({data:upstream})},issues:{
    listForRepo:()=>{},create:async o=>{created.push(o);existing.push({...o,user:{login:'github-actions[bot]'}})},createComment:async o=>comments.push(o)
  }},paginate:async()=>existing};
  return {created,comments,logs,run:()=>check({github,context:{repo:{owner:'rock-solid-sites',repo:'ASES'},eventName,issue:{number:1}},core:{info:x=>logs.push(x)},approved})};
}
test('current release match: no alert, issue receipt on demand',async()=>{
  const h=harness(release(),[],'issues');assert.equal((await h.run()).kind,'match');assert.equal(h.created.length,0);assert.equal(h.comments.length,1);
});
test('new release alerts once, even with existing closed receipt',async()=>{
  const h=harness(release(newer,changed));assert.equal((await h.run()).kind,'new-release');await h.run();assert.equal(h.created.length,1);
});
test('same tag changed digest is a distinct review, no silent adoption',async()=>{
  const h=harness(release(approved.tag,changed));assert.equal((await h.run()).kind,'changed-asset');assert.equal(h.created.length,1);assert.match(h.created[0].body,/Do not adopt/);
});
test('different exact digests produce separate receipts, even with same prefix',async()=>{
  const a='sha256:'+'a'.repeat(63)+'1',b='sha256:'+'a'.repeat(63)+'2',old=[];
  const h=harness(release(newer,a),old);await h.run();const h2=harness(release(newer,b),old);await h2.run();assert.equal(h2.created.length,1);
});
test('older upstream is not called an upgrade',async()=>{
  const h=harness(release(older,changed));assert.equal((await h.run()).kind,'older-upstream');assert.match(h.created[0].body,/do not downgrade/);
});
test('missing/invalid/duplicate asset reports and fails closed',async()=>{
  for(const assets of [[],[{name:approved.asset,digest:null}],[{name:approved.asset,digest:expected},{name:approved.asset,digest:expected}]]){
    const h=harness({...release(),assets});await assert.rejects(h.run(),/could not be verified/);assert.equal(h.created.length,1);await assert.rejects(h.run());assert.equal(h.created.length,1);
  }
});
test('malformed authority or nonstable response rejected',()=>{
  assert.throws(()=>validate({...approved,extraction:1.5}));assert.throws(()=>compare(approved,{...release(),prerelease:true}));assert.throws(()=>compare(approved,{...release(),tag_name:'v1.2.3-rc'}));
});
test('human or PR marker does not suppress bot notification',async()=>{
  const old=[];const h=harness(release(newer,changed),old);await h.run();old[0].user.login='human';const h2=harness(release(newer,changed),old);await h2.run();assert.equal(h2.created.length,1);
});
