"""Exploratory candidates. Exact source verification, no target execution."""
import ast,copy,hashlib,json,os,re,subprocess,sys
from pathlib import Path
from fusion import encode,verify,contiguous,graph_anchors
from expansion import expand
from expansion_worker import artifact,sha,require

CAP=16384
def selected(p):return {r["path"]:{i for s in r["spans"] for i in range(s["start"]-1,s["end"])} for r in p["source"]}
def update(p,files,path,lines):
    rec=next((r for r in p["source"] if r["path"]==path),None)
    f=files[path]
    if rec is None:
        rec={"path":path,"sha256":f["sha256"],"total_lines":len(f["lines"]),"complete":False,"spans":[]};p["source"].append(rec)
    rec["spans"]=contiguous(f["lines"],lines);rec["complete"]=len(lines)==len(f["lines"])
    p["omitted_candidates"]=[x for x in p["omitted_candidates"] if x!=path]
def inventory(files):
    go={p:"\n".join(f["lines"]) for p,f in files.items() if p.endswith(".go")}
    env=dict(os.environ,GO111MODULE="off",GOWORK="off",GOTOOLCHAIN="local",GOPROXY="off",GOSUMDB="off")
    raw=subprocess.check_output(["go","run",str(Path(__file__).with_name("syntax.go"))],input=encode(go),env=env,timeout=90) if go else b"{}"
    result=json.loads(raw)
    for p,f in files.items():
        if not p.endswith(".py"):continue
        try:t=ast.parse("\n".join(f["lines"]))
        except SyntaxError:continue
        result[p]=[{"name":n.name,"kind":"type" if isinstance(n,ast.ClassDef) else "function","start":min([n.lineno]+[d.lineno for d in n.decorator_list]),"end":n.end_lineno,"refs":[]} for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
    for p,nodes in result.items():
        for n in nodes:
            require(1<=n["start"]<=n["end"]<=len(files[p]["lines"]),"invalid syntax span")
    return result
def defs(p,idx):
    out=[];ls=selected(p)
    for path,lines in ls.items():
        for n in idx.get(path,[]):
            rng=set(range(n["start"]-1,n["end"]))
            if rng&lines:out.append((path,n,rng,lines))
    return out
def adaptive(packet,files,idx,cap):
    # Frozen preservation-first greedy policy: whole intersecting declarations <=160 lines,
    # prefer highest already-delivered fraction, then lowest new line cost. Never evict.
    p=copy.deepcopy(packet);original=selected(packet);options=[]
    for path,n,rng,lines in defs(packet,idx):
        new=rng-lines
        if new and len(rng)<=160:
            options.append((-len(rng&lines)/len(rng),len(new),path,n["start"],rng))
    for _,_,path,_,rng in sorted(options,key=lambda x:x[:4]):
        trial=copy.deepcopy(p);old=selected(p).get(path,set());update(trial,files,path,old|rng)
        if len(encode(trial))<=cap:p=trial
    verify(p,files);assert all(ls<=selected(p).get(k,set()) for k,ls in original.items())
    return p
def metrics(packet,idx,checks):
    d=defs(packet,idx);s=selected(packet)
    checks_hit=[]
    for path,phrase in checks:
        r=next((x for x in packet["source"] if x["path"]==path),None)
        checks_hit.append(bool(r and any(phrase in span["text"] for span in r["spans"])))
    return {"bytes":len(encode(packet)),"lines":sum(map(len,s.values())),"files":len(s),"intersecting_definitions":len(d),"complete_definitions":sum(rng<=lines for _,_,rng,lines in d),"checks":checks_hit}
def trace(packet,files,idx,root,anchors,cap):
    # Static reference candidates. Imported package matching uses source-relative
    # directory suffix; local receiver typing is intentionally limited to declared parameters.
    # No inferred type of values returned from calls, dynamic dispatch or runtime reachability.
    path=root["path"];nodes=idx.get(path,[])
    matches=[n for n in nodes if n["name"]==root["symbol"]]
    require(len(matches)==1,"trace root absent or ambiguous")
    flat=[(p,n) for p,nn in sorted(idx.items()) if p.endswith(".go") and not p.endswith("_test.go") for n in nn]
    p=copy.deepcopy(packet);p["source"]=[];p["omitted_candidates"]=[];p["trace"]={"root":root,"semantics":"static syntax candidates, graph anchors rank only; not resolved runtime edges","edges":[],"unresolved":[]}
    queue=[(path,matches[0],0)];seen=set()
    def key(path,n):return (path,n["start"],n["end"])
    def node_add(p,path,n):
        # Entire declarations, not speculative snippets, max 160 lines.
        if n["end"]-n["start"]+1>160:return None
        trial=copy.deepcopy(p);old=selected(trial).get(path,set());update(trial,files,path,old|set(range(n["start"]-1,n["end"])))
        return trial if len(encode(trial))<=cap else None
    def candidates(src,ref):
        hits=[]
        for dest,n in flat:
            if n["name"]!=ref["name"]:continue
            if ref["kind"]=="type_literal" and n["kind"]!="type":continue
            if ref["package"]:
                pkg=ref["package"];directory=str(Path(dest).parent)
                if not (pkg.endswith("/"+directory) or ("/" not in directory and pkg.endswith("/"+directory))):continue
                if ref["receiver"] and n.get("receiver")!=ref["receiver"]:continue
                if not ref["receiver"] and n.get("receiver"):continue
            elif not ref["qualifier"]:
                if Path(src).parent!=Path(dest).parent or n.get("receiver"):continue
            else:
                # Unknown receiver: never resolve by spelling alone.
                continue
            hits.append((dest,n))
        return sorted(hits,key=lambda x:(-len(anchors.get(x[0],set())&set(range(x[1]["start"]-1,x[1]["end"]))),x[0],x[1]["start"]))
    while queue and len(seen)<16:
        src,n,depth=queue.pop(0)
        if key(src,n) in seen:continue
        trial=node_add(p,src,n)
        if trial is None:continue
        p=trial;seen.add(key(src,n))
        if depth>=3:continue
        refs=sorted(n["refs"],key=lambda x:(x["kind"]!="call",x["line"],x["name"]))
        for ref in refs:
            hits=candidates(src,ref)
            if len(hits)!=1:
                if ref["qualifier"] and not ref["package"] and len(p["trace"]["unresolved"])<12:
                    u={"from":src,"line":ref["line"],"reference":ref["qualifier"]+"."+ref["name"],"reason":"receiver type or declaration not resolved"}
                    trial=copy.deepcopy(p);trial["trace"]["unresolved"].append(u)
                    if len(encode(trial))<=cap:p=trial
                continue
            dest,target=hits[0]
            if key(dest,target)==key(src,n):continue
            trial=node_add(p,dest,target)
            if trial is None:continue
            edge={"from":{"path":src,"line":ref["line"]},"to":{"path":dest,"range":[target["start"],target["end"]],"name":target["name"],"kind":target["kind"]},"kind":ref["kind"],"resolution":"unique static syntax candidate; not runtime proof","graph_anchor_lines":len(anchors.get(dest,set())&set(range(target["start"]-1,target["end"])))}
            if edge in trial["trace"]["edges"]:continue
            trial["trace"]["edges"].append(edge)
            if len(encode(trial))>cap:continue
            p=trial;queue.append((dest,target,depth+1))
    # Fill remaining capacity with whole original verified spans, keeping trace metadata in cap.
    for r in packet["source"]:
        for span in r["spans"]:
            trial=copy.deepcopy(p);old=selected(trial).get(r["path"],set());update(trial,files,r["path"],old|set(range(span["start"]-1,span["end"])))
            if len(encode(trial))<=cap:p=trial
    verify(p,files)
    lines=selected(p)
    for e in p["trace"]["edges"]:
        assert e["from"]["line"]-1 in lines[e["from"]["path"]]
        a,b=e["to"]["range"];assert set(range(a-1,b))<=lines[e["to"]["path"]]
    assert len(encode(p))<=cap
    return p
def load_case(case):
    refs=case["refs"];c=artifact(refs["cache"],"source-cache",{"cache.json":32768,"source-store.json":160*1024*1024,"inventory.json":32*1024*1024,"graph.tar.gz":512*1024*1024,"graph-receipt.json":32768})
    cm=json.loads(c["cache.json"]);store=json.loads(c["source-store.json"])
    assert sha(c["source-store.json"])==cm["source_sha256"]==case["source_sha256"] and sha(c["inventory.json"])==cm["inventory_sha256"]
    a=artifact(refs["packet"],"source-packet",{"packet.json":131072,"prompt.txt":131072,"receipt.json":65536});assert sha(a["packet.json"])==case["packet_sha256"]
    p=json.loads(a["packet.json"]);assert (p["repository"],p["revision"])==(store["repository"],store["revision"])==(case["repo"],case["revision"])
    verify(p,store["files"])
    anchors={}
    if refs.get("graph"):
        # Only approved verified artifact; archive member names selected from its own receipt,
        # not executed or extracted. Existing native explore output supplies anchors.
        g=artifact(refs["graph"],"source-graph-evidence",case["graph_caps"])
        rows=json.loads(g["receipts.json"])
        ex=[x for x in rows if x["op"]=="explore"];assert len(ex)==1
        anchors,audit=graph_anchors(g[ex[0]["stdout"]].decode(),store["files"])
        assert audit["verified_numbered_lines"]==p["scope"]["graph_verified_lines"]
    return p,store,anchors
def main():
    protocol=json.loads(Path("protocol.json").read_bytes());manifest=json.loads(Path("manifest.json").read_bytes());out=Path(os.environ["RUNNER_TEMP"])/"candidate-results";out.mkdir()
    report={"protocol_sha256":sha(Path("protocol.json").read_bytes()),"cases":{},"controls":{}}
    for case in manifest:
        cid=case["id"];p,store,anchors=load_case(case);files=store["files"];idx=inventory(files);cap=protocol["cap"];checks=protocol["checks"].get(cid,[])
        assert len(encode(p))<=cap
        q=adaptive(p,files,idx,cap)
        row={"baseline":metrics(p,idx,checks),"adaptive":metrics(q,idx,checks),"preserved_all":all(v<=selected(q).get(k,set()) for k,v in selected(p).items()),"native_anchor_lines":sum(map(len,anchors.values()))}
        for tag,obj in (("base",p),("adaptive",q)):
            (out/(cid+"-"+tag+".json")).write_bytes(encode(obj))
        if cid in protocol["trace_roots"]:
            t=trace(p,files,idx,protocol["trace_roots"][cid],anchors,cap);row["trace"]=metrics(t,idx,checks);row["trace"]["static_edges"]=len(t["trace"]["edges"]);row["trace"]["unresolved"]=len(t["trace"]["unresolved"]);row["trace"]["preserved_prior_lines"]=sum(len(v&selected(t).get(k,set())) for k,v in selected(p).items())
            (out/(cid+"-trace.json")).write_bytes(encode(t))
        if cid=="trigger-lexical":
            selector={"path":"spindle/ci_types.go","symbol":"PipelineLogData"};d,merged=expand(p,store,selector,8192);a,b=d["requested_range"]
            full=copy.deepcopy(d);full["spans"]=contiguous(files[d["path"]]["lines"],set(range(a-1,b)));full["view"]="contiguous";full["evidence_rule"]="Complete requested declaration, including previously delivered lines; unread source remains unknown."
            assert len(encode(full))<=8192 and full["spans"][0]["text"]=="\n".join(files[d["path"]]["lines"][a-1:b])
            row["views"]={"delta_bytes":len(encode(d)),"contiguous_bytes":len(encode(full)),"delta_lines":d["added_lines"],"contiguous_lines":b-a+1,"duplicate_lines":d["already_delivered_lines"]}
            for name,obj in (("delta",d),("contiguous",full)):(out/("view-"+name+".json")).write_bytes(encode(obj))
        report["cases"][cid]=row
    # Synthetic negative controls: ambiguous same-name local methods, unknown receiver, unsupported C, oversized declarations.
    fixture={"repository":"fixture","revision":"a"*40,"files":{"a.go":{"sha256":"1"*64,"lines":["package x","func A() { x.F() }","func F() {}","type X struct{}","func (x X) F() {}"]},"z.c":{"sha256":"2"*64,"lines":["int f() { return 1; }"]}}}
    f=fixture["files"];idx=inventory(f);p={"repository":"fixture","revision":"a"*40,"question":"A","scope":{"eligible_files":2},"source":[],"omitted_candidates":["a.go","z.c"]};update(p,f,"a.go",{1});update(p,f,"z.c",{0})
    t=trace(p,f,idx,{"path":"a.go","symbol":"A"},{},CAP);assert not t["trace"]["edges"] and t["trace"]["unresolved"]
    assert "z.c" not in idx
    huge=copy.deepcopy(f);huge["big.py"]={"sha256":"3"*64,"lines":["def long():"]+["    pass"]*170};q=copy.deepcopy(p);update(q,huge,"big.py",{0});h=adaptive(q,huge,inventory(huge),CAP);assert len(selected(h)["big.py"])==1
    report["controls"]={"unknown_receiver_not_resolved":True,"unsupported_language":True,"oversized_definition_preserved":True}
    (out/"report.json").write_bytes(encode(report));print(json.dumps(report))
    with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("out="+str(out)+"\n")
if __name__=="__main__":main()
