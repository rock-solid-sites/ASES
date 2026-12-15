"""Frozen six-case retrospective diagnosis, then matched extraction comparison."""
import argparse,json,pathlib,zipfile,time,collections
from discover import rank
from region_extraction import index,project,diagnose
from fusion import encode,verify,hits
from run import sha,dump
P=pathlib.Path;HERE=P(__file__).resolve().parent
def main():
    a=argparse.ArgumentParser();a.add_argument("--case",required=True);a.add_argument("--out",required=True);args=a.parse_args()
    o=P(args.out);o.mkdir(parents=True,exist_ok=False)
    bundle=None
    for folder,manifest in [(HERE/"evidence/question-planning-20261215","new-artifacts.tsv"),(HERE/"evidence/holdout-adaptive-20261215","artifacts.tsv")]:
        for line in (folder/manifest).read_text().splitlines():
            _,h,name=line.split("\t")
            if name.endswith("-"+args.case):
                bundle=folder/(name+".zip");assert sha(bundle.read_bytes())==h.removeprefix("sha256:")
    assert bundle is not None
    with zipfile.ZipFile(bundle) as z:
        store=json.loads(z.read("source-store.json"));report=json.loads(z.read("result.json"));explore=z.read("graph.txt").decode()
        baselines={b:json.loads(z.read(f"packet-{b}.json")) for b in (8192,16384,32768)}
    files=store["files"];repo=store["repository"];rev=store["revision"];question=baselines[16384]["question"];checks=report["checks"]
    assert all(p["repository"]==repo and p["revision"]==rev and p["question"]==question for p in baselines.values())
    start=time.perf_counter();idx=index(files,question,explore);index_time=time.perf_counter()-start
    original=[p for _,p,_ in rank(files,question)[0]];improved=idx[0];targets=sorted(set(p for p,s in checks))
    ranks={p:{"original":original.index(p)+1 if p in original else None,"alternate":improved.index(p)+1 if p in improved else None,"graph":p in idx[3],"definitions":idx[2][p][1]} for p in targets}
    recall=[]
    for k in (4,8,16):
        for name,order in [("original",original),("alternate",improved)]:
            recall.append({"ranker":name,"k":k,"files":sum(p in order[:k] for p in targets),"checks":sum(p in order[:k] for p,s in checks)})
    rows=[]
    for b in (8192,16384,32768):
        base=baselines[b];verify(base,files)
        # V3 can supplement from top16; this is an upper envelope, not actual admission.
        rows.append({"arm":"fusion-v3","budget":b,"hits":hits(base,checks),"bytes":len(encode(base)),"loss":diagnose(base,checks,original[:16],files),"paths":[r["path"] for r in base["source"]]})
        for label,order in [("original",original),("alternate",improved)]:
            paths=order[:8]
            for mode in ("window","definition"):
                t=time.perf_counter();p,rec=project(files,question,repo,rev,idx,paths,b,mode);elapsed=time.perf_counter()-t
                name=label+"-"+mode
                (o/(name+"-"+str(b)+".json")).write_bytes(encode(p))
                rows.append({"arm":name,"budget":b,"hits":hits(p,checks),"bytes":len(encode(p)),"loss":diagnose(p,checks,paths,files),"paths":[r["path"] for r in p["source"]],"receipts":rec,"seconds":elapsed})
        for mode,allocation in [("window","fair"),("definition","fair"),("definition","focus")]:
            paths=improved[:16]
            t=time.perf_counter();p,rec=project(files,question,repo,rev,idx,paths,b,mode,allocation);elapsed=time.perf_counter()-t
            name="wide-"+mode+"-"+allocation
            (o/(name+"-"+str(b)+".json")).write_bytes(encode(p))
            rows.append({"arm":name,"budget":b,"hits":hits(p,checks),"bytes":len(encode(p)),"loss":diagnose(p,checks,paths,files),"paths":[r["path"] for r in p["source"]],"receipts":rec,"seconds":elapsed})
    # Full-file upper bound only, gold paths NEVER passed to projector.
    dump(o/"result.json",{"case":args.case,"checks":checks,"repo":repo,"revision":rev,"target_ranks":ranks,"target_files":len(targets),"candidate_recall":recall,"index_seconds":index_time,"rows":rows})
    print(json.dumps({"case":args.case,"ranks":ranks,"rows":[{"arm":r["arm"],"budget":r["budget"],"hits":len(r["hits"]),"loss":dict(collections.Counter(x["state"] for x in r["loss"]))} for r in rows]}))
if __name__=="__main__":main()
