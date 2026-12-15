import argparse,json,os,pathlib,shutil,subprocess,time,zipfile
from discover import source
from fusion import encode,verify,hits,contiguous
from fusion_v3 import fused,render
from region_extraction import index,project
from structural_locality import imports
from implementation_use import candidates,variants
from run import dump,sha,norm
P=pathlib.Path;HERE=P(__file__).resolve().parent
def main():
    a=argparse.ArgumentParser();a.add_argument("--case",required=True);a.add_argument("--worker",required=True);a.add_argument("--out",required=True);args=a.parse_args()
    o=P(args.out).resolve();o.mkdir(parents=True,exist_ok=False)
    cases=json.loads((HERE/"implementation-use-cases.json").read_text());c=next((x for x in cases if x["id"]==args.case),None);heldout=c is not None
    if c:
        inv,files,total=source(c["repo"],c["rev"],o/"source.git");shutil.rmtree(o/"source.git")
        baseline=o/"baseline";env=dict(os.environ,B2_CACHE_ENABLED="false",CODEGRAPH_RESULT_DIR=str(baseline))
        ops=[{"op":"status"},{"op":"explore","question":c["question"],"max_files":8}]
        with (o/"baseline.log").open("wb") as log:subprocess.run(["bash",str(P(args.worker)/".github/scripts/codegraph-public-explore.sh"),c["repo"],"codegraph-v1\n"+json.dumps({"requests":ops}),c["rev"]],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=300,check=True)
        receipts=json.loads((baseline/"receipts.json").read_text());explore="\n".join((baseline/x["stdout"]).read_text() for x in receipts if x["op"]=="explore")
        dump(o/"source-store.json",{"repository":c["repo"],"revision":c["rev"],"files":files});(o/"graph.txt").write_text(explore)
    else:
        bundle=None
        for folder,manifest in [("structural-locality-20261215","artifacts.tsv"),("question-planning-20261215","new-artifacts.tsv"),("holdout-adaptive-20261215","artifacts.tsv")]:
            folder=HERE/"evidence"/folder
            for row in (folder/manifest).read_text().splitlines():
                _,h,name=row.split("\t")
                if name.endswith("-"+args.case):
                    bundle=folder/(name+".zip");assert sha(bundle.read_bytes())==h.removeprefix("sha256:")
        assert bundle
        with zipfile.ZipFile(bundle) as z:
            store=json.loads(z.read("source-store.json"));report=json.loads(z.read("result.json"));explore=z.read("graph.txt").decode()
            question=report.get("question") or json.loads(z.read("packet-16384.json"))["question"]
        files=store["files"];c={"id":args.case,"repo":store["repository"],"rev":store["revision"],"question":question,"checks":report["checks"]}
    q,repo,rev=c["question"],c["repo"],c["rev"];checks=c["checks"]
    for p,s in checks:assert norm(s) in norm("\n".join(files[p]["lines"])),(p,s)
    t=time.perf_counter();idx=index(files,q,explore);edges,counts=imports(files);links,stats=candidates(files,edges);prep=time.perf_counter()-t
    rows=[]
    for b in (8192,16384,32768):
        base,_=project(files,q,repo,rev,idx,idx[0][:8],b,"definition","focus")
        v3,_=fused(files,q,repo,rev,explore,b)
        arms={"fusion-v3":(v3,[]),**variants(files,q,repo,rev,idx,edges,links,b,base)}
        for arm,(p,rec) in arms.items():
            verify(p,files);assert len(encode(p))<=b
            key=arm+"-"+str(b);(o/(key+".json")).write_bytes(encode(p));(o/(key+".txt")).write_text(render(p))
            rows.append({"arm":arm,"budget":b,"hits":hits(p,checks),"bytes":len(encode(p)),"prompt_bytes":len(render(p).encode()),"paths":[r["path"] for r in p["source"]],"bridges":rec})
    if heldout:
        # Oracle-known-file comparator, not a filename-blind/persistent baseline.
        import copy
        p=copy.deepcopy(v3);p["source"]=[];p["omitted_candidates"]=[]
        for path in dict.fromkeys(x[0] for x in checks):
            f=files[path];p["source"].append({"path":path,"sha256":f["sha256"],"total_lines":len(f["lines"]),"complete":True,"spans":contiguous(f["lines"],set(range(len(f["lines"]))))})
        verify(p,files);(o/"known-files.txt").write_text(render(p));(o/"known-files.json").write_bytes(encode(p))
    dump(o/"result.json",{"case":args.case,"heldout":heldout,"repo":repo,"revision":rev,"question":q,"checks":checks,"rubric":c.get("rubric",[]),"prep_seconds":prep,"relation_counts":counts,"use_counts":stats,"rank8":idx[0][:8],"rows":rows})
    print(json.dumps({"case":args.case,"rows":[{"arm":r["arm"],"budget":r["budget"],"n":len(r["hits"]),"bytes":r["bytes"],"bridges":len(r["bridges"])} for r in rows]}))
if __name__=="__main__":main()
