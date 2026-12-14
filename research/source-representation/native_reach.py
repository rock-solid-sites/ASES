"""Fresh native Reach extraction of a pinned public Gleam source root."""
import argparse,hashlib,json,os,pathlib,re,subprocess,sys,tarfile,tempfile,time,sqlite3
from represent import BASE,check,sha,dump,read,git,render,validate,zopen
P=pathlib.Path
def materialize(repo,rev,root,dest):
    check(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo) and re.fullmatch(r"[0-9a-f]{40}",rev),"exact public GitHub source required")
    check(re.fullmatch(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*",root),"invalid root")
    with tempfile.TemporaryDirectory() as d:
        env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GIT_CONFIG_GLOBAL="/dev/null",GIT_CONFIG_SYSTEM="/dev/null")
        git("init","-q",d,env=env);git("-C",d,"-c","credential.helper=","fetch","--depth=1","--no-tags","https://github.com/"+repo+".git",rev,env=env)
        check(git("-C",d,"rev-parse","FETCH_HEAD",env=env).decode().strip()==rev,"source mismatch")
        entries=git("-C",d,"ls-tree","-rl","-z",rev,"--",root,env=env).split(b"\0")
        inv={};nbytes=0
        for e in entries:
            if not e:continue
            meta,path=e.split(b"\t",1);mode,kind,oid,size=meta.split()
            f=path.decode("utf-8").removeprefix(root+"/")
            check(mode in (b"100644",b"100755") and kind==b"blob" and not f.startswith("/") and ".." not in P(f).parts,"unsafe source member "+f)
            nbytes+=int(size);check(len(inv)<1024 and nbytes<=32*1024*1024,"scope too large")
            raw=git("-C",d,"cat-file","blob",oid.decode(),env=env)
            target=dest/f;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
            inv[f]=sha(raw)
        check(any(f.endswith(".gleam") for f in inv),"no native Gleam files")
        return inv
def extract(a,o,src,inv):
    t=time.perf_counter()
    # Exact existing exporter, only parameterize the previously hardcoded Glance install path.
    exporter=BASE/"semantic-contract/export_reach.exs"
    script=exporter.read_text()
    old='Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin")'
    check(script.count(old)==1,"unexpected exporter source")
    adapter=script.replace(old,'Path.wildcard(System.fetch_env!("GLANCE_BUILD_ROOT") <> "/*/ebin")')
    local=o/"export_reach.exs";local.write_text(adapter)
    env=dict(os.environ,FIXTURE_ROOT=str(src),RESULTS=str(o),GLANCE_BUILD_ROOT=str(P(a.analyzer).resolve()/"glance/build/dev/erlang"))
    with (o/"reach.log").open("wb") as f:
        subprocess.run(["mix","run","--no-start",str(local)],cwd=P(a.analyzer).resolve()/"analyzer",env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
    raw=read(o/"reach-sites.json")
    check(raw["source_inventory"]==inv,"source inventory mismatch")
    check(raw["modules"]==sum(f.endswith(".gleam") for f in inv),"native module inventory mismatch")
    ident=lambda v:f'{v["module"]}:{v["function"]}/{v["arity"]}'
    rel=[];bad=[];sites=[];seen=set()
    for r in raw["sites"]:
        file=r["file"];i,j=r["start"],r["end"]
        key=(file,i,j)
        check(file in inv and key not in seen,"duplicate or unadmitted site");seen.add(key)
        b=(src/file).read_bytes()
        if not (0<=i<j<=len(b)) or (r["token"] is not None and b[i:j].decode("utf-8",errors="replace")!=r["token"]):
            bad.append(r);continue
        ev=[{"file":file,"start_byte":i,"end_byte":j,"method":"reach_ir_callee_span"}]
        targets=r["targets"]
        direct=r["resolution"] in ("local","imported") and len(targets)==1
        origin=ident(targets[0]["caller"]) if direct else file+"@"+str(i)
        dest=ident(targets[0]["callee"]) if direct else None
        rel.append({"kind":"direct_call" if direct else "unknown_target","from":origin,"to":dest,"status":"observed" if direct else "unresolved","evidence":ev,"assumptions":["Reach static direct binding; independent compiler verification not run" if direct else str(r["resolution"])]})
        if file==a.file:
            sites.append({"from":origin,"to":dest,"kind":rel[-1]["kind"],"site":b[i:j].decode("utf-8"),"line":b[:i].count(b"\n")+1,"file":a.root+"/"+file})
    packet=validate({"schema":"ases-semantic-relationships-v0.1","source":{"revision":a.revision,"root":a.root,"target":"native-gleam"},"provider":{"name":"reach","version":"b4123f70bbb51de7d77019b8964f62e50e36e6ec + phase4 patch "+sha((BASE/"phase4/reach.patch").read_bytes())},"coverage":{"scope":"native Gleam tagged IR sites in exact root","complete":False,"limitations":["not exhaustive AST coverage; unresolved sites are not absent dependencies","unverified direct bindings; rejected span sites: "+str(len(bad))]},"relationships":rel})
    dump(o/"semantic.json",packet);dump(o/"rejected-sites.json",bad)
    source=(src/a.file).read_bytes();defs=[]
    for n,line in enumerate(source.decode().splitlines(),1):
        m=re.match(r"^(?:pub )?fn ([a-z_][a-z_0-9]*)\(",line)
        if m:defs.append({"symbol":m[1],"file":a.root+"/"+a.file,"line":n})
    return raw,packet,sites,defs,bad,time.perf_counter()-t
def graph(a,o):
    w=P(a.worker).resolve()
    check(git("-C",w,"rev-parse","HEAD").decode().strip()==a.worker_revision and not git("-C",w,"status","--porcelain","--untracked-files=no").strip(),"worker mismatch")
    archive=P(a.archive).resolve()
    env=dict(os.environ,B2_CACHE_ENABLED="false",CODEGRAPH_PORTABLE_ARCHIVE=str(archive),CODEGRAPH_RESULT_DIR=str(o/"codegraph"),CODEGRAPH_PORTABLE_MODE="restore" if a.digest else "export")
    if a.digest:env["CODEGRAPH_PORTABLE_SHA256"]=a.digest
    else:env.pop("CODEGRAPH_PORTABLE_SHA256",None)
    body="codegraph-v1\n"+json.dumps({"requests":[{"op":"status"},{"op":"files","filter":a.root,"pattern":"**/*.gleam"}]})
    t=time.perf_counter()
    subprocess.run(["bash",str(w/".github/scripts/codegraph-public-explore.sh"),a.repo,body,a.revision],check=True,env=env)
    cgtime=time.perf_counter()-t
    receipts=read(o/"codegraph/receipts.json")
    check(len(receipts)==2 and all(r["status"]=="ok" for r in receipts),"failed CodeGraph operations")
    digest=sha(archive.read_bytes());check(digest==(a.digest or read(o/"codegraph/portable-archive-receipt.json")["sha256"]),"archive mismatch")
    with tarfile.open(archive,"r:gz") as tar:
        ms=[m for m in tar.getmembers() if m.isfile() and m.name.removeprefix("./")==".codegraph/codegraph.db"]
        check(len(ms)==1,"missing graph DB")
        with tempfile.TemporaryDirectory() as d:
            db=P(d)/"graph.db";db.write_bytes(tar.extractfile(ms[0]).read())
            with sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True) as c:
                check(c.execute("pragma quick_check").fetchone()[0]=="ok","database integrity")
                files=[r[0] for r in c.execute("select distinct file_path from nodes where file_path like '%.gleam' order by file_path")]
    return files,digest,cgtime,sum(r["stdout_bytes"] for r in receipts)
def main():
    p=argparse.ArgumentParser()
    for n in ("repo","revision","root","file","worker","worker-revision","archive","analyzer","out"):p.add_argument("--"+n,required=True)
    p.add_argument("--digest");a=p.parse_args()
    check(a.file.endswith(".gleam") and not a.file.startswith("/") and ".." not in P(a.file).parts,"invalid file")
    o=P(a.out).resolve();o.mkdir(parents=True,exist_ok=False)
    t=time.perf_counter()
    with tempfile.TemporaryDirectory() as d:
        src=P(d);inv=materialize(a.repo,a.revision,a.root,src)
        check(a.file in inv,"focus file outside source scope")
        dump(o/"inventory.json",inv);fetch=time.perf_counter()-t
        raw,packet,sites,defs,bad,native=extract(a,o,src,inv)
    files,digest,cgtime,baselinebytes=graph(a,o)
    view={"source":a.repo+"@"+a.revision,"notes":["Native Reach static observations and CodeGraph native coverage are distinct; no full semantic completeness.","No untrusted target build or runtime execution.","Unresolved owner is a source offset, not invented symbol identity."],"groups":[{"name":"Native source declarations","rows":defs},{"name":"Native call sites","rows":sites}],"coverage":{"native_modules":raw["modules"],"source_root_files":len(inv),"native_codegraph_node_paths":files,"native_sites":len(packet["relationships"]),"rejected_sites":len(bad),"focus_file":a.root+"/"+a.file},"comparison":{"selected_direct":sum(s["to"] is not None for s in sites),"selected_unknown":sum(s["to"] is None for s in sites),"codegraph_native_gleam_paths":len(files),"baseline_status_files_bytes":baselinebytes},"archive_sha256":digest}
    render(o,view);dump(o/"metrics.json",{"source_fetch_seconds":fetch,"native_extract_and_project_seconds":native,"codegraph_seconds":cgtime,"view_json_bytes":(o/"view.json").stat().st_size,"view_md_bytes":(o/"view.md").stat().st_size})
if __name__=="__main__":main()
