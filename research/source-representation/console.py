"""Single structured-request front door. Only trusted executor options select runtime/archives."""
import argparse,json,os,pathlib,re,subprocess,sys,tempfile,time
from represent import check,dump,read,git,sha
P=pathlib.Path
HERE=P(__file__).resolve().parent
def request(path):
    r=read(path)
    common={"repository","revision","intent","max_rows","max_bytes"}
    check(isinstance(r,dict) and isinstance(r.get("repository"),str) and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",r["repository"]) and isinstance(r.get("revision"),str) and re.fullmatch(r"[0-9a-f]{40}",r["revision"]),"exact public GitHub repository and revision required")
    i=r.get("intent");check(i in ("structure","call-sites"),"unsupported intent")
    check(set(r)<=common|({"operations"} if i=="structure" else {"file","focus","root"}),"unknown request field")
    for k,default,lo,hi in (("max_rows",60,1,200),("max_bytes",8192,2048,65536)):
        v=r.setdefault(k,default);check(type(v)==int and lo<=v<=hi,"invalid "+k)
    if i=="structure":
        check(isinstance(r.get("operations"),list) and 1<=len(r["operations"])<=20,"native operations required")
    else:
        f=r.get("file");check(isinstance(f,str) and not f.startswith("/") and ".." not in P(f).parts,"exact file required")
        if f.endswith(".py"):
            check("root" not in r and isinstance(r.get("focus"),list),"Python class method focus required")
        elif f.endswith(".gleam"):
            check("focus" not in r,"Gleam call-sites scope is file, not function")
            root=r.setdefault("root","src");check(isinstance(root,str) and f.startswith(root+"/"),"file must be under root")
        else:raise ValueError("no qualified call-site extractor for file; use structure intent")
    return r
def structural(a,r,out):
    out.mkdir()
    w=P(a.worker).resolve()
    check(git("-C",w,"rev-parse","HEAD").decode().strip()==a.worker_revision and not git("-C",w,"status","--porcelain","--untracked-files=no").strip(),"worker mismatch")
    env=dict(os.environ,B2_CACHE_ENABLED="false",CODEGRAPH_PORTABLE_ARCHIVE=str(P(a.archive).resolve()),CODEGRAPH_RESULT_DIR=str(out/"codegraph"),CODEGRAPH_PORTABLE_MODE="restore" if a.digest else "export")
    if a.digest:env["CODEGRAPH_PORTABLE_SHA256"]=a.digest
    else:env.pop("CODEGRAPH_PORTABLE_SHA256",None)
    t=time.perf_counter()
    subprocess.run(["bash",str(w/".github/scripts/codegraph-public-explore.sh"),r["repository"],"codegraph-v1\n"+json.dumps({"requests":r["operations"]}),r["revision"]],env=env,check=True)
    receipts=read(out/"codegraph/receipts.json")
    check(len(receipts)==len(r["operations"]) and all(x["status"]=="ok" for x in receipts),"failed native operation")
    digest=sha(P(a.archive).read_bytes())
    check(digest==(a.digest or read(out/"codegraph/portable-archive-receipt.json")["sha256"]),"archive mismatch")
    rows=[]
    for x in receipts:
        raw=out/"codegraph"/x["stdout"];b=raw.read_bytes()
        rows.append({"op":x["op"],"request":x["request"],"raw_file":"full/codegraph/"+x["stdout"],"raw_bytes":len(b),"upstream_limited":x["upstream_limit_indicated"],"ambiguous":x["ambiguous"],"empty":x["empty_indicated"],"excerpt":b[:1000].decode("utf-8",errors="replace"),"excerpt_truncated":len(b)>1000})
    dump(out/"view.json",{"source":r["repository"]+"@"+r["revision"],"notes":["CodeGraph structural evidence only; excerpts may be truncated; raw native results retained."],"groups":[{"name":"Native operations","rows":rows}],"archive_sha256":digest})
    dump(out/"metrics.json",{"codegraph_seconds":time.perf_counter()-t})
def compact(out,view,r,route,raw_prefix='full/'):
    """Bound rows and bytes mechanically. No omitted row is represented as absence."""
    groups=[{"name":g["name"],"rows":[],"total_rows":len(g["rows"])} for g in view["groups"]]
    result={"schema":"source-representation-view-v1","source":view["source"],"route":route,"notes":view["notes"],"coverage":view.get("coverage",{}),"full_view":raw_prefix+"view.json","raw_evidence":raw_prefix,"groups":groups}
    encode=lambda:json.dumps(result,ensure_ascii=False,separators=(",",":")).encode("utf-8")
    # Preserve scope metadata; report an explicit reference when metadata exceeds budget.
    if len(encode())>r["max_bytes"]//2:
        result["coverage"]={"detail":"full/view.json"}
    count=0
    for index in range(max((g["total_rows"] for g in groups),default=0)):
        for n,g in enumerate(groups):
            if index>=g["total_rows"] or count>=r["max_rows"]:continue
            row=dict(view["groups"][n]["rows"][index])
            if "raw_file" in row and row["raw_file"].startswith("full/"):row["raw_file"]=raw_prefix+row["raw_file"][5:]
            g["rows"].append(row)
            if len(encode())+512>r["max_bytes"]:g["rows"].pop();continue
            count+=1
    result["omitted_rows"]=sum(g["total_rows"]-len(g["rows"]) for g in groups)
    check(len(encode())<=r["max_bytes"],"compact metadata exceeds byte budget")
    (out/"answer.json").write_bytes(encode())
    lines=["# "+result["source"],"", "Route: "+route+"; omitted rows: "+str(result["omitted_rows"]), "",*["- "+n for n in result["notes"]]]
    for g in groups:
        lines+=["","## "+g["name"]+" ("+str(len(g["rows"]))+"/"+str(g["total_rows"])+")"]
        for x in g["rows"]:
            if "from" in x:
                location=(x.get("file","")+":"+str(x.get("line",""))).strip(":")
                lines.append("- "+str(x["from"])+" → "+str(x.get("to") or "unresolved")+" ["+str(x.get("kind","relationship"))+"]"+(" — "+location if location else "")+(" — "+str(x["site"]) if "site" in x else ""))
            elif "symbol" in x:lines.append("- "+str(x["symbol"])+(" — "+str(x.get("file",""))+":"+str(x.get("line","")) if "file" in x else ""))
            elif "op" in x:lines.append("- "+str(x["op"])+" — "+x["raw_file"]+" ("+str(x["raw_bytes"])+" bytes; raw output retained)")
            else:lines.append("- "+json.dumps(x,ensure_ascii=False,separators=(",",":")))
    lines+=["","Full view: "+raw_prefix+"view.json; full provider receipts and evidence: "+raw_prefix+"."]
    (out/"answer.md").write_text("\n".join(lines)+"\n")
def main():
    p=argparse.ArgumentParser()
    for k in ("request","worker","worker-revision","archive","out"):p.add_argument("--"+k,required=True)
    p.add_argument("--digest");p.add_argument("--analyzer")
    a=p.parse_args();r=request(P(a.request));out=P(a.out).resolve();out.mkdir(parents=True,exist_ok=False)
    full=out/"full"
    common=["--repo",r["repository"],"--revision",r["revision"],"--worker",str(P(a.worker).resolve()),"--worker-revision",a.worker_revision,"--archive",str(P(a.archive).resolve()),"--out",str(full)]
    if a.digest:common+=["--digest",a.digest]
    if r["intent"]=="structure":
        route="codegraph";structural(a,r,full)
    elif r["file"].endswith(".py"):
        route="codegraph+python-ast"
        q=out/"extractor-request.json";dump(q,{"file":r["file"],"focus":r["focus"]})
        subprocess.run([sys.executable,str(HERE/"represent.py"),"public-python",*common,"--request",str(q)],check=True)
    else:
        route="reach-native+codegraph-coverage"
        check(a.analyzer,"native Reach runtime required on admitted worker (setup-native.sh)")
        subprocess.run([sys.executable,str(HERE/"native_reach.py"),*common,"--root",r["root"],"--file",r["file"].removeprefix(r["root"]+"/"),"--analyzer",str(P(a.analyzer).resolve())],check=True)
    compact(out,read(full/"view.json"),r,route)
    dump(out/"receipt.json",{"source":r["repository"]+"@"+r["revision"],"route":route,"request":r,"worker_revision":a.worker_revision,"answer_sha256":sha((out/"answer.json").read_bytes()),"full_view_sha256":sha((full/"view.json").read_bytes()),"archive_sha256":sha(P(a.archive).read_bytes())})
    print(out/"answer.json")
if __name__=="__main__":main()
