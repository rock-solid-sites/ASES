"""Bounded source representations over the existing qualified instruments."""
import argparse,ast,hashlib,io,json,os,pathlib,re,sqlite3,subprocess,sys,tarfile,tempfile,time,zipfile
P=pathlib.Path
BASE=P(__file__).resolve().parents[1]/"reach-glimpse-fixtures"
sys.path.insert(0,str(BASE/"semantic-contract"))
from validate import validate
from adapt_phase4 import convert
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n")
def read(p):return json.loads(p.read_text())
def check(ok,msg):
    if not ok:raise ValueError(msg)
def zopen(path,digest):
    b=path.read_bytes();check(sha(b)==digest,"archive digest mismatch")
    return zipfile.ZipFile(io.BytesIO(b))
def git(*args,**kw):return subprocess.check_output(["git",*map(str,args)],**kw)
def packet(raw,file,rev,focus):
    tree=ast.parse(raw,filename=file)
    starts=[0]
    for line in raw.splitlines(keepends=True):starts.append(starts[-1]+len(line))
    rows=[];defs=[]
    for cls in tree.body:
        if not isinstance(cls,ast.ClassDef):continue
        methods={n.name:n for n in cls.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
        for name,fn in methods.items():
            owner=cls.name+"."+name
            if owner not in focus:continue
            defs.append({"symbol":owner,"file":file,"line":fn.lineno,"end_line":fn.end_lineno})
            receiver=fn.args.args[0].arg if fn.args.args else None
            class Calls(ast.NodeVisitor):
                def visit_FunctionDef(self,n):pass
                visit_AsyncFunctionDef=visit_FunctionDef
                visit_ClassDef=visit_FunctionDef
                visit_Lambda=visit_FunctionDef
                def visit_Call(self,n):
                    f=n.func
                    candidate=isinstance(f,ast.Attribute) and isinstance(f.value,ast.Name) and f.value.id==receiver and f.attr in methods
                    a=starts[f.lineno-1]+f.col_offset;b=starts[f.end_lineno-1]+f.end_col_offset
                    rows.append({"kind":"candidate_target" if candidate else "unknown_target","from":owner,"to":cls.name+"."+f.attr if candidate else None,"status":"candidate" if candidate else "unresolved","evidence":[{"file":file,"start_byte":a,"end_byte":b,"method":"python_ast_call_site"}],"assumptions":["same-class receiver candidate; overrides/reassignment not excluded" if candidate else "no qualified resolver"]})
                    self.generic_visit(n)
            v=Calls()
            for stmt in fn.body:v.visit(stmt)
    check(len(defs)==len(focus) and {d["symbol"] for d in defs}==set(focus),"missing/ambiguous focus")
    p=validate({"schema":"ases-semantic-relationships-v0.1","source":{"revision":rev,"root":".","target":"native-python"},"provider":{"name":"python-ast-scoped","version":sys.version.split()[0]},"coverage":{"scope":file+" selected top-level class methods","complete":False,"limitations":["excludes nested function/class/lambda bodies and decorators/defaults","receiver targets are candidates; other targets unknown"]},"relationships":rows})
    return p,defs
def graph_pairs(archive,file,focus):
    with tarfile.open(archive,"r:gz") as tar:
        ms=[m for m in tar.getmembers() if m.isfile() and m.name.removeprefix("./")==".codegraph/codegraph.db"]
        check(len(ms)==1,"missing graph DB")
        data=tar.extractfile(ms[0]).read()
    with tempfile.TemporaryDirectory() as d:
        db=P(d)/"graph.db";db.write_bytes(data)
        with sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
            check(conn.execute("pragma quick_check").fetchone()[0]=="ok","bad database")
            nodes={i:(q,p,k) for i,q,p,k in conn.execute("select id,qualified_name,file_path,kind from nodes")}
            norm=lambda s:(s or "").replace("::",".")
            selected={}
            for s in focus:
                ids=[i for i,(q,p,k) in nodes.items() if p==file and (norm(q)==s or norm(q).endswith("."+s))]
                check(len(ids)==1,"CodeGraph missing/ambiguous "+s)
                selected[ids[0]]=s
            rows=[]
            for a,b,k,line in conn.execute("select source,target,kind,line from edges where kind in ('calls','references')"):
                if a in selected and b in nodes:
                    q,p,_=nodes[b];rows.append({"from":selected[a],"to":norm(q),"kind":k,"file":p,"line":line})
            return sorted(rows,key=lambda r:json.dumps(r,sort_keys=True))
def render(out,v):
    dump(out/"view.json",v)
    lines=["# Source representation","",v["source"],"",*["- "+n for n in v["notes"]]]
    for g in v["groups"]:
        lines+=["","## "+g["name"],""]+["- "+json.dumps(r,separators=(",",":")) for r in g["rows"]]
    (out/"view.md").write_text("\n".join(lines)+"\n")
def public(a,o):
    req=read(P(a.request));check(set(req)=={"file","focus"},"request fields")
    f,focus=req["file"],req["focus"]
    check(isinstance(f,str) and f.endswith(".py") and not f.startswith("/") and ".." not in P(f).parts,"bad path")
    check(isinstance(focus,list) and 0<len(focus)<=8 and all(isinstance(s,str) and re.fullmatch(r"[A-Za-z_]\w*\.[A-Za-z_]\w*",s) for s in focus) and len(set(focus))==len(focus),"bad focus")
    check(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",a.repo) and re.fullmatch(r"[0-9a-f]{40}",a.revision),"public exact GitHub source required")
    w=P(a.worker).resolve();check(git("-C",w,"rev-parse","HEAD").decode().strip()==a.worker_revision and not git("-C",w,"status","--porcelain","--untracked-files=no").strip(),"worker mismatch")
    archive=P(a.archive).resolve()
    env=dict(os.environ,B2_CACHE_ENABLED="false",CODEGRAPH_PORTABLE_ARCHIVE=str(archive),CODEGRAPH_RESULT_DIR=str(o/"codegraph"),CODEGRAPH_PORTABLE_MODE="restore" if a.digest else "export")
    if a.digest:env["CODEGRAPH_PORTABLE_SHA256"]=a.digest
    else:env.pop("CODEGRAPH_PORTABLE_SHA256",None)
    body="codegraph-v1\n"+json.dumps({"requests":[{"op":"callees","symbol":s.split(".")[-1],"file":f,"limit":500} for s in focus]})
    t=time.perf_counter()
    subprocess.run(["bash",str(w/".github/scripts/codegraph-public-explore.sh"),a.repo,body,a.revision],check=True,env=env)
    cgtime=time.perf_counter()-t
    receipts=read(o/"codegraph/receipts.json");check(len(receipts)==len(focus) and all(r["status"]=="ok" for r in receipts),"failed operation")
    digest=sha(archive.read_bytes());check(digest==(a.digest or read(o/"codegraph/portable-archive-receipt.json")["sha256"]),"archive mismatch")
    t=time.perf_counter()
    with tempfile.TemporaryDirectory() as d:
        e=dict(os.environ,GIT_TERMINAL_PROMPT="0",GIT_CONFIG_GLOBAL="/dev/null",GIT_CONFIG_SYSTEM="/dev/null")
        git("init","-q",d,env=e);git("-C",d,"-c","credential.helper=","fetch","--depth=1","--no-tags","https://github.com/"+a.repo+".git",a.revision,env=e)
        check(git("-C",d,"rev-parse","FETCH_HEAD",env=e).decode().strip()==a.revision,"source mismatch")
        inventory={}
        for entry in git("-C",d,"ls-tree","-r","-z",a.revision,env=e).split(b"\0"):
            if not entry:continue
            meta,path=entry.split(b"\t",1);mode,kind,oid=meta.split()
            if mode in (b"100644",b"100755") and kind==b"blob":inventory[path.decode()]=oid.decode()
        check(f in inventory,"not a tracked regular file")
        raw=git("-C",d,"show",a.revision+":"+f,env=e)
    fetch=time.perf_counter()-t;t=time.perf_counter()
    p,defs=packet(raw,f,a.revision,focus);pairs=graph_pairs(archive,f,focus)
    dump(o/"semantic.json",p);dump(o/"inventory.json",inventory)
    rows=[]
    for r in p["relationships"]:
        ev=r["evidence"][0];i,j=ev["start_byte"],ev["end_byte"]
        rows.append({"from":r["from"],"to":r["to"],"kind":r["kind"],"site":raw[i:j].decode(),"line":raw[:i].count(b"\n")+1,"file":f})
    candidates={(r["from"],r["to"]) for r in rows if r["to"]}
    matched={(x,y) for x,y in candidates if any(r["from"]==x and (r["to"]==y or r["to"].endswith("."+y)) and r["kind"]=="calls" and r["file"]==f for r in pairs)}
    v={"source":a.repo+"@"+a.revision,"notes":["Separate CodeGraph and source AST evidence; candidates are not runtime resolution.","Unknown sites retained; selected scope only."],"groups":[{"name":"Definitions","rows":defs},{"name":"Source call sites","rows":rows},{"name":"CodeGraph relationships","rows":pairs}],"coverage":{"tracked_files":len(inventory),"tracked_python":sum(x.endswith(".py") for x in inventory),"analyzed_files":1,"source_sha256":sha(raw)},"comparison":{"candidate_pairs":sorted(candidates),"matched":sorted(matched),"not_matched":sorted(candidates-matched),"unknown_sites":sum(r["to"] is None for r in rows),"baseline_raw_bytes":sum(r["stdout_bytes"] for r in receipts),"receipt_flags":[{k:r.get(k) for k in ("ambiguous","upstream_limit_indicated","empty_indicated")} for r in receipts]},"archive_sha256":digest}
    render(o,v);dump(o/"metrics.json",{"codegraph_seconds":cgtime,"source_fetch_seconds":fetch,"projection_seconds":time.perf_counter()-t,"view_json_bytes":(o/"view.json").stat().st_size,"view_md_bytes":(o/"view.md").stat().st_size,"archive_bytes":archive.stat().st_size})
def gleam(a,o):
    t=time.perf_counter()
    with zopen(BASE/"module-scale/evidence/analysis.zip","0173cc2fcc0a0441a9b354e0566999e027ae60fa845f4cdf2e1deac046169bf2") as z:
        c=json.loads(z.read("comparison.json"));r=json.loads(z.read("reach.json"));raw=z.read("baseline-src/gleam/option.gleam")
        check(sha(raw)=="c4262367b1dae88ba87f978496439f84d00a3f1adc00e5d92a4dad757c9cf6f6","source hash mismatch")
        focus=set(a.symbol or c["selected"]);check(focus<=set(c["selected"]),"outside qualified scope")
        native={tuple(p) for p in c["providers"]["reach_native"]["pairs"] if p[0] in focus}
        lowered={tuple(p) for p in c["providers"]["codegraph_generated"]["pairs"] if p[0] in focus}
        oracle={tuple(p) for p in c["oracle_internal_pairs"] if p[0] in focus}
        dynamic=[{"symbol":s,"count":n,"status":"unresolved"} for s,n in c["dynamic_call_sites_in_generated_ast"].items() if s in focus and n]
        defs=[]
        for s in sorted(focus):
            if s.startswith("gleam/option:"):
                name=s.split(":")[1].split("/")[0]
                for i,l in enumerate(raw.decode().splitlines(),1):
                    if re.match(r"^(?:pub )?fn "+re.escape(name)+r"\(",l):defs.append({"symbol":s,"file":"src/gleam/option.gleam","line":i})
        groups=[{"name":"Source declarations","rows":defs}]
        for name,ps in (("Native Reach",native),("Generated CodeGraph",lowered),("Independent generated oracle",oracle)):
            groups.append({"name":name,"rows":[{"from":x,"to":y} for x,y in sorted(ps)]})
        groups.append({"name":"Unresolved generated dynamic sites","rows":dynamic})
        render(o,{"source":"gleam-lang/stdlib@38bd7a182af93976a206361a4bb752e9fa7e9427 + archived probe harness","notes":["Retained evidence; no live extraction.","Native and generated identities remain separate. Declaration lines are not edge spans."],"groups":groups,"coverage":{"native_files":r["files"],"native_unknown_sites":len(r["unknown"]),"focus":sorted(focus)},"comparison":{"generated_agreement":len(lowered&oracle),"oracle_pairs":len(oracle),"native_only":sorted(native-lowered),"dynamic_sites":sum(x["count"] for x in dynamic),"baseline_comparison_bytes":len(z.read("comparison.json"))}})
    p=convert(BASE/"phase4/qualified.zip")
    with zopen(BASE/"semantic-contract/evidence/reach-inventory-qualified.zip","9250fdf42d81c8147a44255b63f725ecb5841c09aeb8b8100c27bf3ed6163d90") as z:
        q=validate(json.loads(z.read("reach-contract.json")));check(p["source"]==q["source"],"different snapshot")
        dump(o/"fixture-native.json",p);dump(o/"fixture-reach.json",q);dump(o/"fixture-counts.json",json.loads(z.read("comparison.json"))["counts"])
    dump(o/"metrics.json",{"projection_seconds":time.perf_counter()-t,"view_json_bytes":(o/"view.json").stat().st_size,"view_md_bytes":(o/"view.md").stat().st_size})
if __name__=="__main__":
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="mode",required=True)
    x=s.add_parser("public-python")
    for n in ("worker","worker-revision","repo","revision","request","archive","out"):x.add_argument("--"+n,required=True)
    x.add_argument("--digest")
    x=s.add_parser("retained-gleam");x.add_argument("--out",required=True);x.add_argument("--symbol",action="append")
    a=p.parse_args();o=P(a.out).resolve();o.mkdir(parents=True,exist_ok=False)
    (public if a.mode=="public-python" else gleam)(a,o)
