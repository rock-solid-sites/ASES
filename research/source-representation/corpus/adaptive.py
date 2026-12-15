"""Verified source projection from an existing representation bundle; no model, no rebuild."""
import argparse,json,pathlib,re,zipfile
from run import sha,dump
from reproject_v2 import render
P=pathlib.Path
NODE=re.compile(r"^(\d+)\t(.*)$")
def load_bundle(archive,expected):
    rawzip=archive.read_bytes()
    if sha(rawzip)!=expected:raise ValueError("bundle digest mismatch")
    with zipfile.ZipFile(archive) as z:
        old=json.loads(z.read("answer.json"));raw=z.read("source.txt")
        if sha(raw)!=old["sha256"]:raise ValueError("source digest mismatch")
        receipts=json.loads(z.read("baseline/receipts.json")) if "baseline/receipts.json" in z.namelist() else []
        outputs={r["op"]:z.read("baseline/"+r["stdout"]).decode(errors="replace") for r in receipts if "baseline/"+r["stdout"] in z.namelist()}
        result=json.loads(z.read("result.json"))
    return old,raw,outputs,result
def node_coverage(node,lines):
    matches=set();mismatches=0
    for l in node.splitlines():
        m=NODE.match(l)
        if not m:continue
        n=int(m[1])
        if 1<=n<=len(lines) and m[2]==lines[n-1]:matches.add(n)
        elif n==len(lines)+1 and not m[2]:continue
        else:mismatches+=1
    return {"verified_lines":len(matches),"total_lines":len(lines),"mismatched_numbered_rows":mismatches,
            "mode":"exact-complete" if len(matches)==len(lines) and not mismatches else "partial" if matches else "no-verified-file-lines"}
def project(old,raw,outputs,request):
    if old["source"]!=request["repository"]+"@"+request["revision"] or old["file"]!=request["file"]:raise ValueError("source scope mismatch")
    if not request["question"].strip() or not isinstance(request["terms"],list) or not all(isinstance(t,str) and t.strip() for t in request["terms"]):raise ValueError("invalid request")
    budget=request["max_bytes"]
    if type(budget)!=int or not 2048<=budget<=65536:raise ValueError("invalid byte budget")
    lines=raw.decode().splitlines();coverage=node_coverage(outputs.get("node",""),lines)
    packet={"source":old["source"],"file":old["file"],"sha256":old["sha256"],"question":request["question"],
        "layer":"exact-source excerpts; CodeGraph relationship evidence separate",
        "scope":{"total_lines":len(lines),"selected_lines":0,"complete":False},
        "limitations":["No inference of absence or runtime target identity from omitted text.","Graph scope is recorded separately; raw relations remain available."],
        "graph":{"verified_file_coverage":coverage,"operations":old.get("graph",{}).get("operations",[]),"raw_evidence":"baseline/"},
        "retrieval":{"scope":"same exact pinned file","available":"source.txt","selector":"identifier-diverse-v2","expansion":"increase max_bytes or request explicit numbered lines"}}
    data=render(packet,lines,request["terms"],budget)
    for s in packet["spans"]:
        assert s["text"]=="\n".join(lines[s["start"]-1:s["end"]])
    return data,packet
def main():
    p=argparse.ArgumentParser();p.add_argument("--bundle",required=True);p.add_argument("--sha256",required=True);p.add_argument("--request",required=True);p.add_argument("--out",required=True);a=p.parse_args()
    old,raw,outputs,_=load_bundle(P(a.bundle),a.sha256);r=json.loads(P(a.request).read_text())
    data,packet=project(old,raw,outputs,r);out=P(a.out);out.mkdir(parents=True,exist_ok=False);(out/"answer.json").write_bytes(data)
    dump(out/"receipt.json",{"bundle_sha256":a.sha256,"source_sha256":old["sha256"],"answer_sha256":sha(data),"request":r,"extractors_run":0,"full_source_and_graph":"retained bundle"})
if __name__=="__main__":main()
