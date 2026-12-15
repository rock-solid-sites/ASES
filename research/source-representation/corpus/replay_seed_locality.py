"""Post-hoc replay over original six + four newly qualified cases."""
import argparse,json,pathlib,time,zipfile
from structural_locality import imports
from region_extraction import index,project
from seed_locality import variants
from fusion import encode,hits,verify
from run import sha,dump
P=pathlib.Path;HERE=P(__file__).resolve().parent
def main():
    a=argparse.ArgumentParser();a.add_argument("--case",required=True);a.add_argument("--out",required=True);args=a.parse_args()
    o=P(args.out);o.mkdir(parents=True,exist_ok=False)
    dirs=[(HERE/"evidence/structural-locality-20261215","artifacts.tsv"),(HERE/"evidence/question-planning-20261215","new-artifacts.tsv"),(HERE/"evidence/holdout-adaptive-20261215","artifacts.tsv")]
    bundle=None
    for folder,manifest in dirs:
        for row in (folder/manifest).read_text().splitlines():
            _,h,name=row.split("\t")
            if name.endswith("-"+args.case):
                bundle=folder/(name+".zip");assert sha(bundle.read_bytes())==h.removeprefix("sha256:")
    assert bundle is not None
    with zipfile.ZipFile(bundle) as z:
        store=json.loads(z.read("source-store.json"));report=json.loads(z.read("result.json"));explore=z.read("graph.txt").decode()
        question=report.get("question") or json.loads(z.read("packet-16384.json"))["question"]
        bases={b:json.loads(z.read("rank8-focus-"+str(b)+".json")) for b in (8192,16384,32768)} if "rank8-focus-8192.json" in z.namelist() else {}
    files=store["files"];repo=store["repository"];rev=store["revision"];checks=report["checks"]
    start=time.perf_counter();idx=index(files,question,explore);edges,counts=imports(files);index_seconds=time.perf_counter()-start
    rows=[]
    for b in (8192,16384,32768):
        base=bases.get(b)
        if base is None:base,_=project(files,question,repo,rev,idx,idx[0][:8],b,"definition","focus")
        verify(base,files)
        t=time.perf_counter();seed,control,linked,receipts,audit=variants(files,question,repo,rev,idx,edges,b,base);seconds=time.perf_counter()-t
        for arm,p in [("rank8-focus",base),("seed",seed),("seed-control",control),("seed-bridge",linked)]:
            verify(p,files);assert len(encode(p))<=b
            (o/(arm+"-"+str(b)+".json")).write_bytes(encode(p))
            rows.append({"arm":arm,"budget":b,"hits":hits(p,checks),"bytes":len(encode(p)),"paths":[r["path"] for r in p["source"]],"bridge":receipts if arm=="seed-bridge" else [],"bridge_admission":audit if arm=="seed-bridge" else {},"variant_seconds":seconds})
    dump(o/"result.json",{"case":args.case,"repo":repo,"revision":rev,"checks":checks,"question":question,"index_seconds":index_seconds,"rows":rows})
    print(json.dumps({"case":args.case,"rows":[{"arm":r["arm"],"budget":r["budget"],"n":len(r["hits"]),"bytes":r["bytes"],"bridges":len(r["bridge"])} for r in rows]}))
if __name__=="__main__":main()
