"""Reproject a verified materialized view without invoking any extractor."""
import argparse,os,pathlib,json
from console import request,compact
from represent import check,read,sha,dump
P=pathlib.Path
def main():
    p=argparse.ArgumentParser()
    for k in ("prior","receipt-sha256","request","out"):p.add_argument("--"+k,required=True)
    a=p.parse_args();prior=P(a.prior).resolve();out=P(a.out).resolve()
    original=prior/"receipt.json"
    check(sha(original.read_bytes())==a.receipt_sha256,"prior receipt digest mismatch")
    receipt=read(original);r=request(P(a.request))
    def semantic(x):return {k:v for k,v in x.items() if k not in ("max_rows","max_bytes")}
    check(semantic(r)==semantic(receipt["request"]),"different examination scope: extraction required")
    full=prior/"full/view.json"
    check(sha(full.read_bytes())==receipt["full_view_sha256"],"prior view digest mismatch")
    v=read(full);check(v["source"]==receipt["source"],"source identity mismatch")
    out.mkdir(parents=True,exist_ok=False)
    # Raw files are retained at the original evidence directory, not duplicated.
    raw=os.path.relpath(prior/"full",out)+"/"
    compact(out,v,r,receipt["route"],raw_prefix=raw)
    dump(out/"receipt.json",{"source":v["source"],"route":receipt["route"],"request":r,"mode":"projection-only","prior_receipt":os.path.relpath(original,out),"prior_receipt_sha256":a.receipt_sha256,"prior_view_sha256":receipt["full_view_sha256"],"answer_sha256":sha((out/"answer.json").read_bytes())})
    print(out/"answer.json")
if __name__=="__main__":main()
