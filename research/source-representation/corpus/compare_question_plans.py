"""Replay question-only plans against frozen exact public source snapshots.
Gold checks are never passed to the selector or planner.
"""
import argparse,json,pathlib,zipfile,time
from question_plan import project,split,admit,plan_prompt
from fusion import encode,hits,verify
from fusion_v3 import render
from run import sha,dump
P=pathlib.Path;HERE=P(__file__).resolve().parent
def main():
    a=argparse.ArgumentParser();a.add_argument("--case",required=True);a.add_argument("--out",required=True);args=a.parse_args()
    o=P(args.out);o.mkdir(parents=True,exist_ok=False)
    base=HERE/"evidence/question-planning-20261215"
    old=HERE/"evidence/holdout-adaptive-20261215"
    bundles={}
    for folder,manifest in [(base,"new-artifacts.tsv"),(old,"artifacts.tsv")]:
        for row in (folder/manifest).read_text().splitlines():
            _,h,name=row.split("\t");p=folder/(name+".zip")
            # Only the selected case is restored.
            if not name.endswith("-"+args.case):continue
            assert sha(p.read_bytes())==h.removeprefix("sha256:")
            bundles[name]=p
    assert len(bundles)==1
    bundle=next(iter(bundles.values()))
    with zipfile.ZipFile(bundle) as z:
        store=json.loads(z.read("source-store.json"));report=json.loads(z.read("result.json"));explore=z.read("graph.txt").decode()
        baselines={b:json.loads(z.read(f"packet-{b}.json")) for b in (8192,16384,32768)}
    question=baselines[16384]["question"];files=store["files"];checks=report["checks"];repo=store["repository"];rev=store["revision"]
    assert all(x["repository"]==repo and x["revision"]==rev and x["question"]==question for x in baselines.values())
    arms={"full-question":[question],"mechanical-split":split(question)}
    plans={}
    with zipfile.ZipFile(base/"plans.zip") as z:
        for model in ("nemotron","ministral3"):
            r=json.loads(z.read("plans/"+model+"--"+args.case+".json"))
            assert r["question"]==question and r["prompt_sha256"]==sha(plan_prompt(question).encode())
            qs=admit(r.get("raw_object")) if r["status"]=="complete" else None
            assert qs==r.get("plan")
            plans[model]={"admitted":qs is not None,"queries":qs,"usage":r.get("usage"),"status":r["status"]}
            if qs is not None:arms[model]=qs
    rows=[]
    for b in (8192,16384,32768):
        p=baselines[b];verify(p,files)
        for arm,queries in [("fusion-v3",None),*arms.items()]:
            t=time.perf_counter()
            if arm=="fusion-v3":packet=p;audit={}
            else:packet,audit=project(files,question,repo,rev,explore,queries,b)
            elapsed=time.perf_counter()-t
            key=f"{arm}-{b}";(o/(key+".json")).write_bytes(encode(packet));(o/(key+".txt")).write_text(render(packet))
            rows.append({"arm":arm,"budget":b,"hits":hits(packet,checks),"bytes":len(encode(packet)),"prompt_bytes":(o/(key+".txt")).stat().st_size,"seconds":elapsed,"paths":[r["path"] for r in packet["source"]],"audit":audit})
    dump(o/"result.json",{"case":args.case,"repo":repo,"revision":rev,"question":question,"checks":checks,"plans":plans,"rows":rows})
    print(json.dumps({"case":args.case,"rows":[{k:r[k] for k in ("arm","budget","hits","bytes","seconds")} for r in rows]}))
if __name__=="__main__":main()
