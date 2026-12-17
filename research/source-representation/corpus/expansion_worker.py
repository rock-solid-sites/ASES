"""External-only verified delta projection; no target acquisition or execution."""
import os,json,re,hashlib,subprocess,zipfile,io
from pathlib import Path
from expansion import expand,coverage
from fusion import encode,verify

def sha(b):return hashlib.sha256(b).hexdigest()
def require(ok,reason):
    if not ok:raise ValueError(reason)
def artifact(ref,expected_name,caps):
    require(set(ref)=={"id","digest","run_id","pin"},"artifact reference schema")
    require(type(ref["id"]) is int and type(ref["run_id"]) is int and re.fullmatch("[a-f0-9]{64}",ref["digest"]) and re.fullmatch("[a-f0-9]{40}",ref["pin"]),"invalid artifact identity")
    repo=os.environ["GITHUB_REPOSITORY"];url=f"repos/{repo}/actions/artifacts/{ref['id']}"
    meta=json.loads(subprocess.check_output(["gh","api",url],timeout=60))
    require(not meta["expired"] and meta["name"]==expected_name and meta["digest"]=="sha256:"+ref["digest"] and meta["workflow_run"]["id"]==ref["run_id"] and meta["workflow_run"]["head_sha"]==ref["pin"],"artifact identity/retention mismatch")
    require(meta["size_in_bytes"]<=sum(caps.values())+1024*1024,"artifact size exceeded")
    raw=subprocess.check_output(["gh","api",url+"/zip"],timeout=120)
    require(sha(raw)==ref["digest"],"artifact digest mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();require(len(names)==len(set(names)) and set(names)<=set(caps),"unexpected archive members")
        require(all(z.getinfo(n).file_size<=caps[n] for n in names),"expanded member exceeds cap")
        return {n:z.read(n) for n in names if n not in ("graph.tar.gz","graph-receipt.json")}
def main():
    req=json.loads(os.environ["SOURCE_REQUEST"]);repo=os.environ["SOURCE_REPO"];rev=os.environ["SOURCE_REV"]
    require(set(req)=={"id","parent","parent_artifact","parent_kind","parent_packet_sha256","cache","source_sha256","selector","budget","version"} and req["version"]==1,"request schema")
    require(re.fullmatch("[a-f0-9]{32}",req["id"]) and re.fullmatch("[a-f0-9]{32}",req["parent"]),"invalid handle")
    c=artifact(req["cache"],"source-cache",{"cache.json":32768,"source-store.json":160*1024*1024,"inventory.json":32*1024*1024,"graph.tar.gz":512*1024*1024,"graph-receipt.json":32768})
    cm=json.loads(c["cache.json"]);store=json.loads(c["source-store.json"])
    require((cm["repo"],cm["revision"],cm["worker_commit"])==(repo,rev,req["cache"]["pin"]),"cache scope mismatch")
    require(sha(c["source-store.json"])==cm["source_sha256"]==req["source_sha256"] and sha(c["inventory.json"])==cm["inventory_sha256"],"source store identity mismatch")
    require((store["repository"],store["revision"])==(repo,rev),"store scope mismatch")
    if req["parent_kind"]=="initial":
        a=artifact(req["parent_artifact"],"source-packet",{"packet.json":131072,"prompt.txt":131072,"receipt.json":65536})
        packet_bytes=a["packet.json"]
    elif req["parent_kind"]=="expansion":
        a=artifact(req["parent_artifact"],"source-expansion",{"delta.json":65536,"state.json":65536,"receipt.json":65536})
        packet_bytes=a["state.json"]
    else:raise ValueError("unsupported parent kind")
    require(sha(packet_bytes)==req["parent_packet_sha256"],"parent packet digest mismatch")
    packet=json.loads(packet_bytes)
    require((packet["repository"],packet["revision"])==(repo,rev),"parent scope mismatch")
    verify(packet,store["files"])
    if req["selector"]=={"coverage":True}:
        delta={"status":"coverage","verified":True,"repository":repo,"revision":rev,**coverage(packet)}
        merged=packet
    else:delta,merged=expand(packet,store,req["selector"],req["budget"])
    delta["evidence_id"]=req["id"];delta["parent_evidence_id"]=req["parent"]
    db=encode(delta);sb=encode(merged)
    require(len(db)<=req["budget"] and len(sb)<=65536,"result cap exceeded")
    out=Path(os.environ["RUNNER_TEMP"])/("expansion-"+req["id"]);out.mkdir()
    rec={"id":req["id"],"parent":req["parent"],"repository":repo,"revision":rev,"worker_commit":os.environ["GITHUB_SHA"],"request_sha256":sha(encode(req)),"delta_sha256":sha(db),"state_sha256":sha(sb),"verified":True,"status":delta["status"],"delta_bytes":len(db),"source_sha256":req["source_sha256"]}
    for name,raw in (("delta.json",db),("state.json",sb),("receipt.json",encode(rec))):(out/name).write_bytes(raw)
    with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("out="+str(out)+"\n")
if __name__=="__main__":main()
