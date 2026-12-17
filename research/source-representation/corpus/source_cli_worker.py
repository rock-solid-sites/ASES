"""General public-source packet worker. Runs on approved external executor, never VPS."""
import argparse,hashlib,json,os,re,shutil,subprocess,time,zipfile
from pathlib import Path
from discover import source
from public_source import normalize
from fusion import encode,verify
from fusion_v3 import fused,render
from run import sha
ENGINE="e1fc8ab27dad45d3fcd2b4269ce3db244454f034"
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def put(p,o):p.write_bytes(encode(o))
def run():
    repo=os.environ["SOURCE_REPO"];rev=os.environ["SOURCE_REV"];req=json.loads(os.environ["SOURCE_REQUEST"])
    assert normalize(repo)[0]==repo and re.fullmatch(r"[0-9a-f]{40}",rev)
    assert set(req)=={"id","question","budget","graph","cache","version"}
    assert re.fullmatch(r"[0-9a-f]{32}",req["id"]) and req["version"]==1
    q=req["question"];budget=req["budget"];graph=req["graph"];prior=req["cache"]
    assert isinstance(q,str) and 0<len(q.strip())<=4000 and budget in (8192,16384,32768) and type(graph) is bool
    root=Path(os.environ["RUNNER_TEMP"])/("source-packet-"+req["id"]);root.mkdir()
    cache=root/"cache";cache.mkdir();out=root/"out";out.mkdir()
    worker_commit=os.environ["GITHUB_SHA"];repo_id=os.environ["GITHUB_REPOSITORY"]
    timings={};start=time.monotonic();source_route="fresh";graph_route="none";new_cache=True
    env={k:v for k,v in os.environ.items() if k not in ("GH_TOKEN","GITHUB_TOKEN","SOURCE_REQUEST")}
    # Do not expose runner/controller credentials to the public target.
    if prior is not None:
        assert set(prior)=={"id","digest","run_id"} and type(prior["id"]) is int and re.fullmatch(r"[a-f0-9]{64}",prior["digest"])
        arc=root/"prior.zip"
        with arc.open("wb") as f:
            subprocess.run(["gh","api",f"repos/{repo_id}/actions/artifacts/{prior['id']}/zip"],stdout=f,check=True,timeout=120)
        assert digest(arc)==prior["digest"],"cached artifact digest mismatch"
        with zipfile.ZipFile(arc) as z:
            allowed={"cache.json","source-store.json","inventory.json","graph.tar.gz","graph-receipt.json"}
            names=z.namelist()
            assert len(set(names))==len(names) and set(names)<=allowed and {"cache.json","source-store.json","inventory.json"}<=set(names)
            caps={"cache.json":32768,"source-store.json":160*1024*1024,"inventory.json":32*1024*1024,"graph.tar.gz":512*1024*1024,"graph-receipt.json":32768}
            for name in names:
                assert z.getinfo(name).file_size<=caps[name]
                with z.open(name) as src,(cache/name).open("wb") as dst:shutil.copyfileobj(src,dst)
        arc.unlink()
        cm=json.loads((cache/"cache.json").read_bytes())
        assert (cm["repo"],cm["revision"],cm["worker_commit"],cm["engine_commit"])==(repo,rev,worker_commit,ENGINE)
        assert digest(cache/"source-store.json")==cm["source_sha256"] and digest(cache/"inventory.json")==cm["inventory_sha256"]
        store=json.loads((cache/"source-store.json").read_bytes())
        assert (store["repository"],store["revision"])==(repo,rev)
        files=store["files"];source_route="artifact-restore";new_cache=False
        if cm["graph_sha256"]:
            assert digest(cache/"graph.tar.gz")==cm["graph_sha256"]
            gr=json.loads((cache/"graph-receipt.json").read_bytes())
            assert (gr["repository"],gr["commit"],gr["sha256"])==(repo,rev,cm["graph_sha256"])
        else:assert not (cache/"graph.tar.gz").exists()
    else:
        # source() uses exact Git object verification; no execution of target code.
        old=os.environ.copy()
        try:
            os.environ.clear();os.environ.update(env)
            inv,files,total=source(repo,rev,root/"source.git")
        finally:os.environ.clear();os.environ.update(old)
        shutil.rmtree(root/"source.git")
        put(cache/"source-store.json",{"repository":repo,"revision":rev,"files":files})
        put(cache/"inventory.json",inv)
    timings["source_seconds"]=time.monotonic()-start;explore=""
    if graph:
        worker=Path(os.environ["RUNNER_TEMP"])/"source-graph-worker"
        assert subprocess.check_output(["git","-C",str(worker),"rev-parse","HEAD"],text=True).strip()==ENGINE
        arc=cache/"graph.tar.gz";baseline=root/"graph-receipts"
        graph_route="restore" if arc.exists() else "export"
        e=dict(env,B2_CACHE_ENABLED="false",CODEGRAPH_RESULT_DIR=str(baseline),CODEGRAPH_PORTABLE_ARCHIVE=str(arc),CODEGRAPH_PORTABLE_MODE=graph_route)
        e.pop("CODEGRAPH_PORTABLE_SHA256",None)
        if graph_route=="restore":e["CODEGRAPH_PORTABLE_SHA256"]=digest(arc)
        ops=[{"op":"status"},{"op":"explore","question":q,"max_files":8}]
        t=time.monotonic()
        with (root/"graph.log").open("wb") as log:
            subprocess.run(["bash",str(worker/".github/scripts/codegraph-public-explore.sh"),repo,"codegraph-v1\n"+json.dumps({"requests":ops}),rev],env=e,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=300)
        timings["graph_seconds"]=time.monotonic()-t
        receipts=json.loads((baseline/"receipts.json").read_bytes())
        assert len([x for x in receipts if x["op"]=="explore"])==1
        explore="\n".join((baseline/x["stdout"]).read_text() for x in receipts if x["op"]=="explore")
        if graph_route=="export":
            gr=json.loads((baseline/"portable-archive-receipt.json").read_bytes())
            assert (gr["repository"],gr["commit"],gr["sha256"])==(repo,rev,digest(arc))
            put(cache/"graph-receipt.json",gr);new_cache=True
        # Keep native receipts off the model-facing artifact.
        shutil.copytree(baseline,root/"native");shutil.copy(root/"graph.log",root/"native/worker.log")
    t=time.monotonic();packet,audit=fused(files,q,repo,rev,explore,budget)
    verify(packet,files);data=encode(packet);assert len(data)<=budget
    prompt=render(packet).encode();(out/"packet.json").write_bytes(data);(out/"prompt.txt").write_bytes(prompt)
    timings["projection_seconds"]=time.monotonic()-t
    cm={"repo":repo,"revision":rev,"worker_commit":worker_commit,"engine_commit":ENGINE,"source_sha256":digest(cache/"source-store.json"),"inventory_sha256":digest(cache/"inventory.json"),"graph_sha256":digest(cache/"graph.tar.gz") if (cache/"graph.tar.gz").exists() else None}
    put(cache/"cache.json",cm)
    receipt={"version":1,"id":req["id"],"repo":repo,"revision":rev,"question_sha256":sha(q.encode()),"budget":budget,"worker_commit":worker_commit,"engine_commit":ENGINE,"source_route":source_route,"graph_route":graph_route,"cache_publish":new_cache,"cache":cm,"prior":prior,"packet_sha256":sha(data),"prompt_sha256":sha(prompt),"packet_bytes":len(data),"prompt_bytes":len(prompt),"verified":True,"graph_verified_lines":packet["scope"]["graph_verified_lines"],"timings":timings}
    put(out/"receipt.json",receipt)
    # Actions upload paths are controlled outputs, never source-derived paths.
    with open(os.environ["GITHUB_OUTPUT"],"a") as f:
        f.write("out="+str(out)+"\ncache="+str(cache)+"\npublish="+str(new_cache).lower()+"\nnative="+str(root/"native")+"\n")
    print(json.dumps({k:receipt[k] for k in ("id","source_route","graph_route","packet_bytes","prompt_bytes","graph_verified_lines","timings")}))
if __name__=="__main__":run()
