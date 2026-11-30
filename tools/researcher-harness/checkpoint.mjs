// Experimental controller-side checkpoint operation; trusted adapters and approved exact intent required.
export async function checkpoint(q, approved, io, mode = "start") {
  const state = {status:"blocked", phase:"validation", head:null, intentId:null, receiptId:null};
  const stop = (status, reason) => ({...state,status,reason});
  const sha = x => typeof x==="string" && /^[0-9a-f]{40}$/.test(x);
  const safePath = p => typeof p==="string" && p.length<=400 && p.split("/").every(s=>s && s!=="." && s!==".." && /^[A-Za-z0-9_. ()+-]+$/.test(s));
  const entry = x => x===null || (x && Object.keys(x).sort().join(",")==="mode,sha" && ["100644","100755"].includes(x.mode) && sha(x.sha));
  const identity = x => JSON.stringify([x.repository,x.branch,x.issueId,x.base,x.commit,x.tree,x.changes.map(c=>[c.path,c.before===null?null:[c.before.mode,c.before.sha],c.after===null?null:[c.after.mode,c.after.sha]])]);
  const valid = x => x && typeof x.repository==="string" && /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(x.repository) && typeof x.branch==="string" && /^[A-Za-z0-9_/-]+$/.test(x.branch) && !x.branch.split("/").some(s=>!s||s==="..") && typeof x.issueId==="string" && /^[0-9a-f-]{36}$/.test(x.issueId) && sha(x.base)&&sha(x.commit)&&sha(x.tree)&&x.base!==x.commit && Array.isArray(x.changes)&&x.changes.length>0&&x.changes.length<=64 && x.changes.every(c=>c&&Object.keys(c).sort().join(",")==="after,before,path"&&safePath(c.path)&&entry(c.before)&&entry(c.after)&&JSON.stringify(c.before)!==JSON.stringify(c.after)) && x.changes.every((c,i)=>i===0||x.changes[i-1].path<c.path);
  if(!["start","recover","resume-pointer"].includes(mode)||!valid(q)||!valid(approved)||identity(q)!==identity(approved)||typeof q.resume!=="string"||!q.resume.trim()||q.resume.length>2000) return stop("blocked","request-or-approval-mismatch");
  // Caller must independently authorize the exact intent, serialize writers, and
  // use start only for a known fresh attempt. resume-pointer requires evidence
  // that no pointer write was attempted or explicit reconciliation of its outcome.
  const key = `${q.issueId}:${q.repository}:${q.branch}:${q.commit}`;
  const intentMark=`RSRH-CHECKPOINT intent ${key}\n`, receiptMark=`RSRH-CHECKPOINT receipt ${key}\n`;
  const intentBody=intentMark+identity(q)+"\n"+q.resume;
  const receiptBody=receiptMark+`Verified remote commit ${q.commit}; tree ${q.tree}; destination ${q.repository}@${q.branch}. Ref must be rechecked on recovery; publication is not scientific acceptance.\n`+q.resume;
  function leaves(t, expected) {
    if(!t||t.sha!==expected||t.truncated!==false||!Array.isArray(t.tree))throw Error("incomplete-tree");
    const all=new Set(), map=new Map();
    for(const e of t.tree) {
      if(typeof e.path!=="string"||all.has(e.path)||!sha(e.sha)||typeof e.mode!=="string"||!["blob","tree","commit"].includes(e.type))throw Error("invalid-tree");
      all.add(e.path);
      if(e.type!=="tree")map.set(e.path,{mode:e.mode,sha:e.sha,type:e.type});
    }
    return map;
  }
  const normalized=e=>e?{mode:e.mode,sha:e.sha}:null;
  async function records(){
    const r=await io.listComments();
    if(!r||!Array.isArray(r.items)||r.truncated||r.next||r.next_cursor||r.hasMore||r.items.some(x=>!x||typeof x.id!=="string"||typeof x.body!=="string")||new Set(r.items.map(x=>x.id)).size!==r.items.length)throw Error("incomplete-comment-collection");
    const get=(mark,body)=>{
      const a=r.items.filter(x=>x.body.startsWith(mark));
      if(a.length>1||a.some(x=>x.body!==body))throw Error("checkpoint-record-conflict");
      return a[0]?.id||null;
    };
    return {intentId:get(intentMark,intentBody),receiptId:get(receiptMark,receiptBody)};
  }
  async function appendAndObserve(body, field) {
    let id=null;
    try {id=await io.appendComment(body);if(typeof id!=="string"||!id)id=null;}catch{}
    const r=await records();Object.assign(state,r);
    if(!r[field]||(id&&id!==r[field]))throw Error("comment-write-unsettled");
  }
  try {
    state.phase="source";
    const c=await io.getCommit(q.commit), b=await io.getCommit(q.base);
    if(c?.sha!==q.commit||b?.sha!==q.base||c?.tree?.sha!==q.tree||!sha(b?.tree?.sha)||!Array.isArray(c.parents)||c.parents.length!==1||c.parents[0].sha!==q.base)return stop("blocked","commit-parent-or-tree-mismatch");
    const [bt,ct]=await Promise.all([io.getTree(b.tree.sha),io.getTree(q.tree)]);
    const a=leaves(bt,b.tree.sha),z=leaves(ct,q.tree), actual=[];
    for(const p of [...new Set([...a.keys(),...z.keys()])].sort()){
      const before=a.get(p),after=z.get(p);
      if(JSON.stringify(before)===JSON.stringify(after))continue;
      if([before,after].some(e=>e&&(e.type!=="blob"||!["100644","100755"].includes(e.mode))))return stop("blocked","nonregular-change");
      actual.push({path:p,before:normalized(before),after:normalized(after)});
    }
    if(identity({...q,changes:actual})!==identity(q))return stop("blocked","changed-path-inventory-mismatch");
    state.phase="reconcile";
    state.head=await io.getRef();
    Object.assign(state,await records());
    if(state.head!==q.base&&state.head!==q.commit)return stop("blocked","destination-head-conflict");
    if(state.receiptId){
      if(!state.intentId||state.head!==q.commit)return stop("blocked","receipt-without-matching-publication");
      state.phase="final-readback";
      state.head=await io.getRef();
      if(state.head!==q.commit)return stop("partial","destination-changed-during-recovery");
      return stop("complete","already-verified");
    }
    if(state.intentId){
      if(state.head!==q.commit)return stop("partial","git-outcome-unsettled-no-auto-retry");
      if(mode!=="resume-pointer")return stop("partial","pointer-outcome-unsettled-no-auto-retry");
    }else{
      if(state.head!==q.base)return stop("blocked","publication-without-retained-intent");
      if(mode!=="start")return stop("partial","no-verified-intent");
      state.phase="intent";
      await appendAndObserve(intentBody,"intentId");
      if(state.receiptId)return stop("blocked","unexpected-receipt");
      state.phase="git";
      state.head=await io.getRef();
      if(state.head!==q.base)return stop("blocked","destination-changed-after-intent");
      try {await io.updateRef(q.base,q.commit);}catch{}
      state.head=await io.getRef();
      if(state.head!==q.commit)return stop("partial","git-outcome-unsettled-no-auto-retry");
    }
    state.phase="pointer";
    state.head=await io.getRef();
    if(state.head!==q.commit)return stop("partial","destination-changed-before-pointer");
    await appendAndObserve(receiptBody,"receiptId");
    if(!state.intentId)return stop("partial","intent-lost");
    state.phase="final-readback";
    state.head=await io.getRef();
    if(state.head!==q.commit)return stop("partial","destination-changed-after-pointer");
    return stop("complete","verified");
  }catch(e){
    const reason = ["incomplete-tree","invalid-tree","incomplete-comment-collection","checkpoint-record-conflict","comment-write-unsettled"].includes(e?.message)?e.message:"observation-unavailable";
    return stop(state.phase==="source"||state.phase==="reconcile"?"blocked":"partial",reason);
  }
}

export function connectorAdapter(tools, cfg) {
  const {repository,branch,issueId,linkId}=cfg;
  const read=async p=>JSON.parse((await tools.mcp__GitHub__fetch({url:`https://api.github.com/repos/${repository}/${p}`,link_id:linkId})).result.content);
  return {
    getCommit:s=>read("git/commits/"+s),
    getTree:s=>read("git/trees/"+s+"?recursive=1"),
    getRef:async()=>{const r=await read("git/ref/heads/"+branch.split("/").map(encodeURIComponent).join("/"));if(r.ref!==`refs/heads/${branch}`||r.object?.type!=="commit")throw Error("wrong-ref");return r.object.sha;},
    updateRef:async(base,target)=>{const r=await tools.mcp__GitHub__update_ref({repository_full_name:repository,branch_name:branch,sha:target,expected_sha:base,force:false,link_id:linkId});if(r.result?.success!==true)throw Error("update-not-confirmed");},
    listComments:async()=>JSON.parse((await tools.mcp__Work_Notes__list_comments({issueId})).text),
    appendComment:async body=>JSON.parse((await tools.mcp__Work_Notes__add_comment({issueId,body})).text).id
  };
}
