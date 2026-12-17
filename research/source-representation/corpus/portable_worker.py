"""Provider-independent lexical worker. No provider API or target execution."""
import argparse,json,time
from pathlib import Path
from fusion import verify,encode
from fusion_v3 import fused,render
import source_inputs as inputs

def project(store,request,out):
    if set(request)!={"id","question","budget","visibility"} or request["visibility"] not in ("public","private"):
        raise ValueError("invalid request")
    if not isinstance(request["id"],str) or not 0<len(request["id"])<=128 or not isinstance(request["question"],str) or not 0<len(request["question"].strip())<=4000 or request["budget"] not in (8192,16384,32768):
        raise ValueError("invalid request limits")
    out=Path(out);out.mkdir(exist_ok=False,parents=True)
    start=time.monotonic()
    packet,_=fused(store["files"],request["question"],store["repository"],store["revision"],"",request["budget"])
    verify(packet,store["files"]);data=encode(packet)
    if len(data)>request["budget"]:raise ValueError("packet exceeds budget")
    prompt=render(packet).replace("supplied public source evidence","supplied source evidence",1).encode()
    stored=inputs.encode(store)
    for name,raw in (("packet.json",data),("prompt.txt",prompt),("source-store.json",stored)):
        (out/name).write_bytes(raw)
    receipt={"version":1,"request_id":request["id"],"visibility":request["visibility"],"repository":store["repository"],"revision":store["revision"],"source_kind":store["kind"],"source_sha256":store["content_sha256"],"request_sha256":inputs.digest(inputs.encode(request)),"packet_sha256":inputs.digest(data),"prompt_sha256":inputs.digest(prompt),"store_sha256":inputs.digest(stored),"packet_bytes":len(data),"budget":request["budget"],"verified":True,"route":"lexical-only","elapsed_seconds":round(time.monotonic()-start,6)}
    (out/"receipt.json").write_bytes(inputs.encode(receipt))
    return receipt
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--request",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--identity");p.add_argument("--git");p.add_argument("--revision");p.add_argument("--tree");p.add_argument("--paths",type=Path)
    p.add_argument("--archive");p.add_argument("--store");p.add_argument("--sha256")
    a=p.parse_args();r=json.loads(a.request.read_bytes())
    if sum(x is not None for x in (a.git,a.tree,a.archive,a.store))!=1:p.error("one input kind required")
    paths=json.loads(a.paths.read_bytes()) if a.paths else None
    if a.git:s=inputs.git(a.git,a.revision,a.identity,paths)
    elif a.tree:s=inputs.tree(a.tree,paths,a.identity)
    elif a.archive:s=inputs.archive(a.archive,a.sha256,a.identity)
    else:s=inputs.restore(a.store,a.sha256)
    project(s,r,a.out)
if __name__=="__main__":main()
