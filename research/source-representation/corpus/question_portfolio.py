"""Bounded portfolio replay of already-computed source projections.
No gold checks influence selection; only final coverage measurement uses them.
"""
import argparse,copy,json,pathlib,zipfile
from fusion import encode,verify,contiguous,hits
from run import sha,dump
P=pathlib.Path;HERE=P(__file__).resolve().parent
def merge(base,extra,files,budget):
    p=copy.deepcopy(base)
    verify(p,files);verify(extra,files)
    if any(p[k]!=extra[k] for k in ("repository","revision","question")):raise ValueError("scope mismatch")
    by={r["path"]:r for r in p["source"]}
    selected={r["path"]:{i for s in r["spans"] for i in range(s["start"]-1,s["end"])} for r in p["source"]}
    p["omitted_candidates"]=[];added=0;skipped=0
    for r in extra["source"]:
        name=r["path"];f=files[name]
        for s in r["spans"]:
            old=selected.get(name,set());new=old|set(range(s["start"]-1,s["end"]))
            if old==new:continue
            fresh=name not in by
            if fresh:
                rec={"path":name,"sha256":f["sha256"],"total_lines":len(f["lines"]),"spans":[],"complete":False}
                p["source"].append(rec);by[name]=rec
            rec=by[name];rec["spans"]=contiguous(f["lines"],new);rec["complete"]=len(new)==len(f["lines"])
            if len(encode(p))<=budget-384:
                selected[name]=new;added+=len(new-old)
            else:
                skipped+=1
                if fresh:p["source"].pop();del by[name]
                else:rec["spans"]=contiguous(f["lines"],old);rec["complete"]=len(old)==len(f["lines"])
    p["omitted_candidates"]=list(dict.fromkeys(n for n in base["omitted_candidates"]+extra["omitted_candidates"] if n not in by))[:6]
    while len(encode(p))>budget and p["omitted_candidates"]:p["omitted_candidates"].pop()
    assert len(encode(p))<=budget
    verify(p,files)
    return p,{"added_lines":added,"skipped_spans":skipped}
def main():
    a=argparse.ArgumentParser();a.add_argument("--case",required=True);a.add_argument("--out",required=True);args=a.parse_args()
    o=P(args.out);o.mkdir(parents=True,exist_ok=False);base=HERE/"evidence/question-planning-20261215";old=HERE/"evidence/holdout-adaptive-20261215"
    source_bundle=None
    for folder,manifest in [(base,"new-artifacts.tsv"),(old,"artifacts.tsv")]:
        for row in (folder/manifest).read_text().splitlines():
            _,h,name=row.split("\t")
            if name.endswith("-"+args.case):
                source_bundle=folder/(name+".zip");assert sha(source_bundle.read_bytes())==h.removeprefix("sha256:")
    with zipfile.ZipFile(source_bundle) as z:store=json.loads(z.read("source-store.json"));report=json.loads(z.read("result.json"))
    files=store["files"];checks=report["checks"];name="question-plan-"+args.case
    path=base/(name+".zip")
    digests={n:h.removeprefix("sha256:") for _,h,n in (l.split("\t") for l in (base/"compare-artifacts.tsv").read_text().splitlines())}
    assert sha(path.read_bytes())==digests[name]
    results=[]
    with zipfile.ZipFile(path) as z:
        for first,second in [("fusion-v3","full-question"),("fusion-v3","nemotron"),("full-question","fusion-v3"),("full-question","nemotron")]:
            p=json.loads(z.read(first+"-8192.json"));q=json.loads(z.read(second+"-8192.json"))
            out,audit=merge(p,q,files,16384)
            key=first+"+"+second
            (o/(key+".json")).write_bytes(encode(out))
            results.append({"arm":key,"hits":hits(out,checks),"bytes":len(encode(out)),**audit})
        baseline=json.loads(z.read("fusion-v3-16384.json"))
        results.append({"arm":"fusion-v3-16384","hits":hits(baseline,checks),"bytes":len(encode(baseline))})
    dump(o/"result.json",{"case":args.case,"checks":len(checks),"rows":results})
    print(json.dumps({"case":args.case,"checks":len(checks),"rows":results}))
if __name__=="__main__":main()
