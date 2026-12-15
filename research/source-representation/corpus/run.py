"""Source-evidence retrieval comparison; no target code execution, no model accuracy claim."""
import argparse,collections,hashlib,json,os,pathlib,re,subprocess,sys,time
P=pathlib.Path
HERE=P(__file__).resolve().parent
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n")
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return " ".join(s.split())
def covers(s,checks):return [i for i,x in enumerate(checks) if norm(x) in norm(s)]
def retrieve(lines,terms,budget=8192):
    # Question-derived terms only. Oracle is never passed in. Rank by distinct matches,
    # then coverage novelty; preserve contiguous source locations, not inferred edges.
    terms=[x.casefold() for x in terms]
    matches=[{t for t in terms if t in l.casefold()} for l in lines]
    chosen=set();seen=set()
    while True:
        candidates=[]
        for i,m in enumerate(matches):
            if not m or i in chosen:continue
            region=set(range(max(0,i-2),min(len(lines),i+3)))
            fresh=region-chosen
            if not fresh:continue
            score=(len(m-seen)*10+len(m),-sum(len(lines[j]) for j in fresh),-i)
            candidates.append((score,i,region))
        if not candidates:break
        _,i,region=max(candidates)
        trial=chosen|region
        if sum(len(lines[j].encode())+12 for j in trial)>budget:break
        chosen=trial;seen|=matches[i]
    spans=[]
    for i in sorted(chosen):
        if not spans or i+1!=spans[-1]["end"]+1:spans.append({"start":i+1,"end":i+1,"text":lines[i]})
        else:spans[-1]["end"]=i+1;spans[-1]["text"]+="\n"+lines[i]
    return spans
def git(*a,**kw):return subprocess.check_output(["git",*map(str,a)],**kw)
def main():
    p=argparse.ArgumentParser();p.add_argument("--case",required=True);p.add_argument("--worker",required=True);p.add_argument("--out",required=True)
    a=p.parse_args();c=next(x for x in json.loads((HERE/"wave1.json").read_text()) if x["id"]==a.case)
    o=P(a.out).resolve();o.mkdir(parents=True,exist_ok=False)
    env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GIT_CONFIG_GLOBAL="/dev/null",GIT_CONFIG_SYSTEM="/dev/null")
    src=o/"source.git";git("init","-q","--bare",src,env=env)
    t=time.perf_counter()
    git("-C",src,"-c","credential.helper=","fetch","--depth=1","--no-tags","https://github.com/"+c["repo"]+".git",c["rev"],env=env)
    assert git("-C",src,"rev-parse","FETCH_HEAD",env=env).decode().strip()==c["rev"]
    inventory=[]
    for entry in git("-C",src,"ls-tree","-rl","-z",c["rev"],env=env).split(b"\0"):
        if not entry:continue
        meta,path=entry.split(b"\t",1);mode,kind,oid,size=meta.split()
        inventory.append({"path":path.decode(),"mode":mode.decode(),"kind":kind.decode(),"oid":oid.decode(),"bytes":int(size) if size!=b"-" else None})
    item=next(x for x in inventory if x["path"]==c["file"])
    assert item["mode"] in ("100644","100755")
    raw=git("-C",src,"show",c["rev"]+":"+c["file"],env=env)
    assert git("hash-object","--stdin",input=raw).decode().strip()==item["oid"]
    # Source data only; never execute imports/builds.
    import shutil
    shutil.rmtree(src)
    text=raw.decode();lines=text.splitlines();fetch=time.perf_counter()-t
    (o/"source.txt").write_bytes(raw)
    dump(o/"inventory.json",inventory)
    lic=[x["path"] for x in inventory if re.search(r"(^|/)(LICENSE|COPYING)([.]|$)",x["path"],re.I)]
    assert covers(text,c["checks"])==list(range(len(c["checks"]))),"independent source oracle mismatch"
    # Existing worker baseline: actual question, full requested file where bounded by CLI,
    # and status. No oracle input. One failed operation must not erase successful evidence.
    baseline=o/"baseline";archive=o/"graph.tar.gz"
    e=dict(os.environ,B2_CACHE_ENABLED="false",CODEGRAPH_PORTABLE_ARCHIVE=str(archive),CODEGRAPH_RESULT_DIR=str(baseline),CODEGRAPH_PORTABLE_MODE="export")
    e.pop("CODEGRAPH_PORTABLE_SHA256",None)
    ops=[{"op":"status"},{"op":"explore","question":c["question"],"max_files":5},{"op":"node","file":c["file"],"offset":1,"limit":1000}]
    t=time.perf_counter()
    r=subprocess.run(["bash",str(P(a.worker)/".github/scripts/codegraph-public-explore.sh"),c["repo"],"codegraph-v1\n"+json.dumps({"requests":ops}),c["rev"]],env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=300)
    cgtime=time.perf_counter()-t;(o/"baseline.log").write_bytes(r.stdout)
    receipts=json.loads((baseline/"receipts.json").read_text()) if (baseline/"receipts.json").exists() else []
    outputs=[]
    for row in receipts:
        path=baseline/row["stdout"]
        if path.is_file():outputs.append(path.read_bytes())
    # Normalized raw output and decoded JSON strings both considered; JSON escaping is not a miss.
    def strings(obj):
        if isinstance(obj,str):yield obj
        elif isinstance(obj,list):
            for x in obj:yield from strings(x)
        elif isinstance(obj,dict):
            for x in obj.values():yield from strings(x)
    def decoded(b):
        s=b.decode(errors="replace")
        try:return s+"\n"+"\n".join(strings(json.loads(s)))
        except ValueError:return s
    base_text="\n".join(decoded(b) for b in outputs)
    t=time.perf_counter();spans=retrieve(lines,c["terms"],budget=6500)
    packet={"source":c["repo"]+"@"+c["rev"],"file":c["file"],"sha256":sha(raw),"question":c["question"],"layer":"source-text (not resolved semantics)","scope":{"total_lines":len(lines),"selected_lines":sum(s["end"]-s["start"]+1 for s in spans),"complete":False},"spans":spans,"limitations":["Lexical excerpt selection; no target identity or runtime authority claim.","No absence inference; omitted lines remain available."],"graph":{"returncode":r.returncode,"receipts":"baseline/receipts.json","operations":[{k:x.get(k) for k in ("op","status","ambiguous","upstream_limit_indicated","empty_indicated")} for x in receipts]}}
    # JSON compact byte cap includes metadata and explicit omissions.
    encode=lambda:json.dumps(packet,ensure_ascii=False,separators=(",",":")).encode()
    while len(encode())>8192 and spans:spans.pop()
    packet["scope"]["selected_lines"]=sum(s["end"]-s["start"]+1 for s in spans)
    assert len(encode())<=8192
    (o/"answer.json").write_bytes(encode())
    (o/"answer.md").write_text("# "+packet["source"]+"\n\n"+c["question"]+"\n\n"+packet["file"]+" — lexical source evidence; omitted lines not examined.\n\n"+"\n\n".join("Lines "+str(s["start"])+"–"+str(s["end"])+"\n\n"+s["text"] for s in spans)+"\n")
    excerpt_text="\n".join(s["text"] for s in spans)
    projection=time.perf_counter()-t
    semantic=None
    if c.get("focus") and r.returncode==0 and archive.exists():
        ar=baseline/"portable-archive-receipt.json"
        if ar.exists():
            digest=json.loads(ar.read_text())["sha256"];assert sha(archive.read_bytes())==digest
            req=o/"semantic-request.json";dump(req,{"repository":c["repo"],"revision":c["rev"],"intent":"call-sites","file":c["file"],"focus":c["focus"],"max_bytes":8192})
            t=time.perf_counter()
            sr=subprocess.run([sys.executable,str(HERE.parent/"console.py"),"--request",str(req),"--worker",a.worker,"--worker-revision","e1fc8ab27dad45d3fcd2b4269ce3db244454f034","--archive",str(archive),"--digest",digest,"--out",str(o/"semantic")],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
            (o/"semantic.log").write_bytes(sr.stdout)
            semantic={"returncode":sr.returncode,"seconds":time.perf_counter()-t}
            if sr.returncode==0:
                v=json.loads((o/"semantic/full/view.json").read_text());semantic.update({"comparison":v["comparison"],"bytes":(o/"semantic/answer.json").stat().st_size})
    result={"id":c["id"],"repo":c["repo"],"revision":c["rev"],"license_metadata":c["license"],"license_paths":lic,"tree_files":len(inventory),"file":c["file"],"oracle":c["checks"],"baseline":{"returncode":r.returncode,"ops":packet["graph"]["operations"],"bytes":sum(map(len,outputs)),"hits":covers(base_text,c["checks"]),"seconds":cgtime},"source_view":{"bytes":len(encode()),"hits":covers(excerpt_text,c["checks"]),"selected_lines":packet["scope"]["selected_lines"],"seconds":projection},"manual_source":{"bytes":len(raw),"lines":len(lines),"hits":list(range(len(c["checks"]))),"fetch_seconds":fetch},"semantic":semantic}
    dump(o/"result.json",result);print(json.dumps(result))
if __name__=="__main__":main()
