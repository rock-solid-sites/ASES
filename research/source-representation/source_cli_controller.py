#!/usr/bin/env python3
"""VPS orchestration only: dispatch public-source evidence jobs and return compact output."""
import argparse,hashlib,json,os,pathlib,re,subprocess,sys,time,uuid,zipfile,io
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/"corpus"))
from public_source import normalize,resolve_head
P=pathlib.Path
REPO="rock-solid-sites/ASES"
BRANCH="tools/source-representation-platform-v2"
WORKFLOW="codegraph-public-explore.yml"
STATE=P("/var/lib/ases-source-v2")
CONFIG=P("/etc/ases-source/platform-v2.json")
ENGINE="e1fc8ab27dad45d3fcd2b4269ce3db244454f034"
def fail(s):raise RuntimeError(s)
def log(s):print(s,file=sys.stderr,flush=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def api(path,body=None,raw=False,missing=False):
    argv=["gh","api",path]
    if body is not None:argv+=["--method","POST","--input","-"]
    r=subprocess.run(argv,input=json.dumps(body).encode() if body is not None else None,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=45)
    if r.returncode:
        if missing and b"HTTP 404" in r.stderr:return None
        fail("GitHub request failed: "+r.stderr.decode(errors="replace")[:500])
    return r.stdout if raw else json.loads(r.stdout) if r.stdout.strip() else None
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    t=p.with_name(p.name+"."+uuid.uuid4().hex+".tmp")
    fd=os.open(t,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    try:
        with os.fdopen(fd,"w") as f:json.dump(v,f,separators=(",",":"),ensure_ascii=False)
        os.replace(t,p)
    finally:
        if t.exists():t.unlink()
def read(p):return json.loads(p.read_text())
def config():
    c=read(CONFIG)
    if c.get("repo")!=REPO or c.get("branch")!=BRANCH or not re.fullmatch(r"[0-9a-f]{40}",c.get("commit","")):fail("invalid deployment pin")
    return c["commit"]
def request_path(rid):
    if not re.fullmatch(r"[0-9a-f]{32}",rid):fail("invalid request ID")
    return STATE/"requests"/(rid+".json")
def cache_path(repo,rev,pin):return STATE/"cache"/(sha((repo+"@"+rev+"@"+pin).encode())+".json")
def artifact(aid):
    a=api(f"repos/{REPO}/actions/artifacts/{aid}",missing=True)
    if not a or a["expired"]:return None
    return a
def cache_for(repo,rev,pin):
    p=cache_path(repo,rev,pin)
    if not p.exists():return None
    c=read(p);a=artifact(c["id"])
    if a is None:
        log("Prior reusable artifact expired or unavailable; source will be acquired anew.")
        return None
    if a["name"]!="source-cache" or a["digest"]!="sha256:"+c["digest"] or a["workflow_run"]["id"]!=c["run_id"] or a["workflow_run"]["head_sha"]!=pin:fail("cache artifact identity mismatch; use --fresh only after diagnosis")
    return c
def submit(a):
    if not a.public:fail("This backend has public inputs/logs/artifacts. Supply --public only for a public repository and non-confidential question.")
    if not a.repo or not a.question:fail("repository and question are required")
    if not 0<len(a.question.strip())<=4000:fail("question must be 1–4000 characters")
    repo,url,_=normalize(a.repo)
    if a.rev and not re.fullmatch(r"[0-9a-fA-F]{40}",a.rev):fail("--rev requires a full 40-hex commit")
    if url.startswith("https://github.com/"):
        meta=api("repos/"+repo)
        if meta.get("private") or meta.get("visibility")!="public":fail("private repository is not admitted")
        repo=meta["full_name"]
        rev=api(f"repos/{repo}/commits/{a.rev or 'HEAD'}")["sha"]
        if a.rev and rev!=a.rev.lower():fail("revision mismatch")
    else:
        rev=a.rev.lower() if a.rev else resolve_head(repo)
    if not re.fullmatch(r"[0-9a-f]{40}",rev):fail("unsupported commit object ID")
    pin=config()
    ref=api(f"repos/{REPO}/git/ref/heads/{BRANCH}")["object"]["sha"]
    if ref!=pin:fail("worker branch differs from installed trusted pin")
    prior=None if a.fresh else cache_for(repo,rev,pin)
    rid=uuid.uuid4().hex
    env={"id":rid,"question":a.question,"budget":a.budget,"graph":a.graph,"cache":prior,"version":1}
    req={"id":rid,"repo":repo,"revision":rev,"pin":pin,"request":env,"state":"dispatch-intent","format":a.format,"created":time.time()}
    path=request_path(rid);save(path,req)
    # Once intent is recorded, never silently re-dispatch after an uncertain API outcome.
    log("Request "+rid+" | "+repo+"@"+rev+" | "+("graph-assisted" if a.graph else "lexical-only"))
    try:
        result=api(f"repos/{REPO}/actions/workflows/{WORKFLOW}/dispatches",{"ref":BRANCH,"inputs":{"repository":repo,"revision":rev,"question":json.dumps(env,separators=(",",":"),ensure_ascii=False)}})
        req["state"]="submitted"
        if isinstance(result,dict) and type(result.get("workflow_run_id")) is int:req["run_id"]=result["workflow_run_id"]
        save(path,req)
    except Exception:
        log("Dispatch outcome uncertain. Inspect with --collect "+rid+"; do not resubmit blindly.")
        raise
    return req
def find_run(req):
    if "run_id" in req:r=api(f"repos/{REPO}/actions/runs/{req['run_id']}")
    else:
        rows=api(f"repos/{REPO}/actions/workflows/{WORKFLOW}/runs?branch=tools%2Fsource-representation-platform-v2&event=workflow_dispatch&per_page=50")["workflow_runs"]
        found=[x for x in rows if x["display_title"]=="ases-source "+req["id"]]
        if len(found)>1:fail("duplicate runs for request")
        if not found:return None
        r=found[0];req["run_id"]=r["id"];save(request_path(req["id"]),req)
    if r["head_sha"]!=req["pin"] or r["head_branch"]!=BRANCH or r["event"]!="workflow_dispatch" or r["display_title"]!="ases-source "+req["id"]:fail("run identity mismatch")
    return r
def collect(req,timeout,fmt=None):
    end=time.monotonic()+timeout;status=None
    while True:
        r=find_run(req)
        if r:
            current=r["status"]
            if current!=status:log("Run "+str(r["id"])+": "+current);status=current
            if current=="completed":break
        if time.monotonic()>=end:
            log("Not terminal; resume: ases-source --collect "+req["id"])
            return 75
        time.sleep(2)
    if r["conclusion"]!="success":
        jobs=api(f"repos/{REPO}/actions/runs/{r['id']}/jobs")["jobs"]
        req["state"]="failed";req["conclusion"]=r["conclusion"];save(request_path(req["id"]),req)
        fail("Worker "+str(r["id"])+" "+r["conclusion"]+": "+", ".join(j["name"]+"="+str(j["conclusion"]) for j in jobs)+"; inspect gh run view "+str(r["id"])+" -R "+REPO+" --log-failed")
    arts=api(f"repos/{REPO}/actions/runs/{r['id']}/artifacts")["artifacts"]
    def exact(name):
        matches=[x for x in arts if x["name"]==name and not x["expired"]]
        if len(matches)!=1:fail("missing or ambiguous "+name+" artifact")
        x=matches[0]
        if not re.fullmatch(r"sha256:[a-f0-9]{64}",x.get("digest","")):fail("artifact digest unavailable")
        return x
    a=exact("source-packet")
    if a["size_in_bytes"]>256*1024:fail("compact artifact too large")
    raw=api(f"repos/{REPO}/actions/artifacts/{a['id']}/zip",raw=True)
    if len(raw)>256*1024 or sha(raw)!=a["digest"][7:]:fail("compact artifact integrity failure")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist()
        if len(names)!=3 or set(names)!={"packet.json","prompt.txt","receipt.json"}:fail("unexpected result files")
        if any(z.getinfo(n).file_size>128*1024 for n in names):fail("result file too large")
        packet=z.read("packet.json");prompt=z.read("prompt.txt");receipt=json.loads(z.read("receipt.json"))
    e=req["request"]
    expect={"id":req["id"],"repo":req["repo"],"revision":req["revision"],"worker_commit":req["pin"],"engine_commit":ENGINE,"question_sha256":sha(e["question"].encode()),"budget":e["budget"],"prior":e["cache"],"packet_sha256":sha(packet),"prompt_sha256":sha(prompt),"packet_bytes":len(packet),"prompt_bytes":len(prompt),"verified":True}
    if any(receipt.get(k)!=v for k,v in expect.items()) or len(packet)>e["budget"]:fail("result receipt mismatch")
    data=json.loads(packet)
    if (data["repository"],data["revision"],data["question"])!=(req["repo"],req["revision"],e["question"]):fail("packet scope mismatch")
    if e["graph"] and receipt["graph_route"] not in ("export","restore"):fail("requested graph evidence not attempted")
    if not e["graph"] and receipt["graph_route"]!="none":fail("unexpected graph operation")
    if receipt["source_route"]!=("artifact-restore" if e["cache"] else "fresh"):fail("source acquisition route mismatch")
    if receipt["cache_publish"]:
        c=exact("source-cache")
        save(cache_path(req["repo"],req["revision"],req["pin"]),{"id":c["id"],"digest":c["digest"][7:],"run_id":r["id"]})
    elif not e["cache"]:fail("missing cache publication")
    receipt.update({"run_id":r["id"],"result_artifact_id":a["id"],"result_artifact_sha256":a["digest"],"controller_elapsed_seconds":round(time.time()-req["created"],3)})
    req["receipt"]=receipt;req["state"]="complete";save(request_path(req["id"]),req)
    log("Verified "+str(receipt["packet_bytes"])+" JSON bytes; "+receipt["source_route"]+"; graph="+receipt["graph_route"]+"; receipt: ases-source --receipt "+req["id"])
    sys.stdout.buffer.write(packet if (fmt or req["format"])=="json" else prompt);sys.stdout.buffer.write(b"\n")
    return 0
def main():
    p=argparse.ArgumentParser(description="Compact public source evidence from pinned approved Git repositories. VPS orchestration only.")
    p.add_argument("repo",nargs="?",help="GitHub owner/repository or approved public HTTPS repository URL");p.add_argument("question",nargs="?")
    p.add_argument("--rev",help="exact commit; defaults to resolved HEAD")
    p.add_argument("--public",action="store_true",help="confirm question and resulting artifacts may be public")
    p.add_argument("--graph",action="store_true",help="include approved CodeGraph exploration; default lexical-only")
    p.add_argument("--budget",type=int,choices=[8192,16384,32768],default=16384)
    p.add_argument("--format",choices=["text","json"],default=None)
    p.add_argument("--fresh",action="store_true",help="explicitly bypass prior source/graph cache")
    p.add_argument("--timeout",type=int,default=240,help="controller wait seconds; resume with --collect")
    m=p.add_mutually_exclusive_group();m.add_argument("--submit",action="store_true",help="submit and print request ID, without waiting");m.add_argument("--collect",metavar="REQUEST_ID");m.add_argument("--receipt",metavar="REQUEST_ID")
    a=p.parse_args()
    if not 1<=a.timeout<=900:p.error("--timeout must be 1–900 seconds")
    try:
        if a.receipt:
            r=read(request_path(a.receipt));print(json.dumps(r.get("receipt",{"id":r["id"],"state":r["state"],"run_id":r.get("run_id")}),indent=2));return 0
        if a.collect:return collect(read(request_path(a.collect)),a.timeout,a.format)
        a.format=a.format or "text";req=submit(a)
        if a.submit:print(req["id"]);return 0
        return collect(req,a.timeout)
    except (RuntimeError,ValueError,KeyError,OSError,subprocess.TimeoutExpired,subprocess.CalledProcessError,zipfile.BadZipFile) as e:
        log("ases-source: "+str(e));return 1
if __name__=="__main__":sys.exit(main())
