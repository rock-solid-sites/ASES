import { checkpoint } from "./checkpoint.mjs";

async function checkpointTests(checkpoint){
  const A="a".repeat(40), B="b".repeat(40), T="c".repeat(40), U="d".repeat(40), F="e".repeat(40), G="f".repeat(40), H="1".repeat(40);
  const q={repository:"example/repo",branch:"test/checkpoint",issueId:"11111111-1111-1111-1111-111111111111",base:A,commit:B,tree:U,changes:[{path:"doc.md",before:{mode:"100644",sha:F},after:{mode:"100644",sha:G}}],resume:"Next: verify."};
  const copy=x=>JSON.parse(JSON.stringify(x));
  function fake(){
    const s={head:A,comments:[],writes:0,moves:0,failAppendAt:0,dropAppendAt:0,failMove:false,dropMove:false,truncated:false,extra:false,commentTruncated:false,changeAfterIntent:false};
    return {s,io:{
      getCommit:async id=>id===A?{sha:A,tree:{sha:T},parents:[]}:{sha:B,tree:{sha:U},parents:[{sha:A}]},
      getTree:async id=>({sha:id,truncated:s.truncated,tree:[{path:"doc.md",type:"blob",mode:"100644",sha:id===T?F:G},...(s.extra&&id===U?[{path:"other",type:"blob",mode:"100644",sha:H}]:[])]}),
      getRef:async()=>s.head,
      updateRef:async(base,target)=>{s.moves++;if(s.head!==base||s.dropMove)throw Error("move lost");s.head=target;if(s.failMove)throw Error("response lost");},
      listComments:async()=>({items:copy(s.comments),...(s.commentTruncated?{truncated:true}:{})}),
      appendComment:async body=>{s.writes++;const id="id-"+s.writes;if(s.dropAppendAt===s.writes)throw Error("not applied");s.comments.push({id,body});if(s.changeAfterIntent&&s.writes===1)s.head=H;if(s.failAppendAt===s.writes)throw Error("response lost");return id;}
    }};
  }
  const results=[];
  async function check(name,fn){try{if(!await fn())throw Error("assertion");results.push({name,pass:true});}catch(e){results.push({name,pass:false,reason:e.message});}}
  await check("complete and replay without mutation",async()=>{const {s,io}=fake();const r=await checkpoint(q,q,io), rr=await checkpoint(q,q,io,"recover");return r.status==="complete"&&rr.reason==="already-verified"&&s.writes===2&&s.moves===1;});
  await check("approval mismatch",async()=>{const {s,io}=fake();return (await checkpoint(q,{...q,branch:"other"},io)).reason==="request-or-approval-mismatch"&&s.writes===0;});
  await check("truncated tree",async()=>{const {s,io}=fake();s.truncated=true;return (await checkpoint(q,q,io)).reason==="incomplete-tree"&&s.writes===0;});
  await check("unexpected changed path",async()=>{const {s,io}=fake();s.extra=true;return (await checkpoint(q,q,io)).reason==="changed-path-inventory-mismatch"&&s.writes===0;});
  await check("wrong parent",async()=>{const {s,io}=fake();const orig=io.getCommit;io.getCommit=async id=>id===B?{sha:B,tree:{sha:U},parents:[{sha:H}]}:orig(id);return (await checkpoint(q,q,io)).reason==="commit-parent-or-tree-mismatch"&&s.writes===0;});
  await check("stale head before intent",async()=>{const {s,io}=fake();s.head=H;return (await checkpoint(q,q,io)).reason==="destination-head-conflict"&&s.writes===0;});
  await check("truncated comment collection",async()=>{const {s,io}=fake();s.commentTruncated=true;return (await checkpoint(q,q,io)).reason==="incomplete-comment-collection"&&s.writes===0;});
  await check("lost intent reply reconciled",async()=>{const {s,io}=fake();s.failAppendAt=1;return (await checkpoint(q,q,io)).status==="complete"&&s.writes===2&&s.moves===1;});
  await check("unknown intent not followed by Git write",async()=>{const {s,io}=fake();s.dropAppendAt=1;return (await checkpoint(q,q,io)).reason==="comment-write-unsettled"&&s.moves===0;});
  await check("head changes after intent",async()=>{const {s,io}=fake();s.changeAfterIntent=true;return (await checkpoint(q,q,io)).reason==="destination-changed-after-intent"&&s.moves===0;});
  await check("lost successful Git response reconciled",async()=>{const {s,io}=fake();s.failMove=true;return (await checkpoint(q,q,io)).status==="complete"&&s.moves===1;});
  await check("unknown Git write not repeated",async()=>{const {s,io}=fake();s.dropMove=true;const r=await checkpoint(q,q,io);const rr=await checkpoint(q,q,io,"recover");return r.status==="partial"&&rr.reason==="git-outcome-unsettled-no-auto-retry"&&s.moves===1&&s.writes===1;});
  await check("lost successful pointer response reconciled",async()=>{const {s,io}=fake();s.failAppendAt=2;return (await checkpoint(q,q,io)).status==="complete"&&s.writes===2;});
  await check("unknown pointer never auto-appended",async()=>{const {s,io}=fake();s.dropAppendAt=2;const r=await checkpoint(q,q,io);const rr=await checkpoint(q,q,io,"recover");return r.status==="partial"&&rr.reason==="pointer-outcome-unsettled-no-auto-retry"&&s.writes===2&&s.moves===1;});
  await check("explicit resume before pointer",async()=>{const {s,io}=fake();s.dropAppendAt=2;await checkpoint(q,q,io);s.dropAppendAt=0;const r=await checkpoint(q,q,io,"resume-pointer");return r.status==="complete"&&s.writes===3&&s.moves===1;});
  await check("duplicate receipt blocks",async()=>{const {s,io}=fake();await checkpoint(q,q,io);s.comments.push({...s.comments[1],id:"duplicate"});return (await checkpoint(q,q,io,"recover")).reason==="checkpoint-record-conflict"&&s.moves===1&&s.writes===2;});
  await check("altered resume conflicts",async()=>{const {s,io}=fake();await checkpoint(q,q,io);return (await checkpoint({...q,resume:"Changed."},q,io,"recover")).reason==="checkpoint-record-conflict";});
  await check("Git publication without intent",async()=>{const {s,io}=fake();s.head=B;return (await checkpoint(q,q,io)).reason==="publication-without-retained-intent"&&s.writes===0;});
  await check("unknown intent recovery is read only",async()=>{const {s,io}=fake();s.dropAppendAt=1;await checkpoint(q,q,io);const r=await checkpoint(q,q,io,"recover");return r.reason==="no-verified-intent"&&s.writes===1&&s.moves===0;});
  await check("head changed while recovering existing receipt",async()=>{const {s,io}=fake();await checkpoint(q,q,io);const orig=io.listComments;io.listComments=async()=>{const r=await orig();s.head=H;return r;};const r=await checkpoint(q,q,io,"recover");return r.status==="partial"&&r.reason==="destination-changed-during-recovery"&&s.moves===1&&s.writes===2;});
  await check("head changed after pointer write",async()=>{const {s,io}=fake();const orig=io.appendComment;io.appendComment=async body=>{const id=await orig(body);if(s.writes===2)s.head=H;return id;};const r=await checkpoint(q,q,io);return r.status==="partial"&&r.reason==="destination-changed-after-pointer"&&s.moves===1&&s.writes===2;});
  return results;
}

const results = await checkpointTests(checkpoint);
for (const r of results) console.log(`${r.pass ? "PASS" : "FAIL"} ${r.name}${r.reason ? ": "+r.reason : ""}`);
if (results.some(r => !r.pass)) process.exitCode = 1;
