"""Prospective new repo/question comparison. Gold checks are evaluation only."""
import argparse,json,os,pathlib,shutil,subprocess,time
from discover import source,rank
from fusion import encode,verify,hits
from fusion_v3 import fused,render
from region_extraction import index,project,diagnose
from structural_locality import imports,route
from run import dump
P=pathlib.Path;HERE=P(__file__).resolve().parent
def main():
    a=argparse.ArgumentParser();a.add_argument("--case",required=True);a.add_argument("--worker",required=True);a.add_argument("--out",required=True);args=a.parse_args()
    c=next(x for x in json.loads((HERE/"structural-locality-cases.json").read_text()) if x["id"]==args.case)
    o=P(args.out).resolve();o.mkdir(parents=True,exist_ok=False)
    inv,files,total=source(c["repo"],c["rev"],o/"source.git");shutil.rmtree(o/"source.git")
    baseline=o/"baseline";env=dict(os.environ,B2_CACHE_ENABLED="false",CODEGRAPH_RESULT_DIR=str(baseline))
    ops=[{"op":"status"},{"op":"explore","question":c["question"],"max_files":8}]
    t=time.perf_counter();r=subprocess.run(["bash",str(P(args.worker)/".github/scripts/codegraph-public-explore.sh"),c["repo"],"codegraph-v1\n"+json.dumps({"requests":ops}),c["rev"]],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=300);graph_seconds=time.perf_counter()-t
    (o/"baseline.log").write_bytes(r.stdout)
    receipts=json.loads((baseline/"receipts.json").read_text()) if (baseline/"receipts.json").exists() else []
    explore="\n".join((baseline/x["stdout"]).read_text() for x in receipts if x["op"]=="explore");(o/"graph.txt").write_text(explore)
    t=time.perf_counter();idx=index(files,c["question"],explore);edges,counts=imports(files);paths,mode,neighbors=route(files,c["question"],idx,edges);index_seconds=time.perf_counter()-t
    dump(o/"source-store.json",{"repository":c["repo"],"revision":c["rev"],"files":files});dump(o/"inventory.json",inv);dump(o/"relations.json",edges)
    original=[p for _,p,_ in rank(files,c["question"])[0]]
    rows=[]
    for b in (8192,16384,32768):
        for arm,order,alloc in [("fusion-v3",None,None),("rank8-fair",idx[0][:8],"fair"),("rank8-focus",idx[0][:8],"focus"),("related-fair",paths,"fair"),("related-focus",paths,"focus"),("routed",paths,mode)]:
            t=time.perf_counter()
            if arm=="fusion-v3":p,audit=fused(files,c["question"],c["repo"],c["rev"],explore,b);rec=[];pool=original[:16]
            else:p,rec=project(files,c["question"],c["repo"],c["rev"],idx,order,b,"definition",alloc);pool=order
            elapsed=time.perf_counter()-t
            verify(p,files);key=arm+"-"+str(b);(o/(key+".json")).write_bytes(encode(p));(o/(key+".txt")).write_text(render(p))
            rows.append({"arm":arm,"budget":b,"hits":hits(p,c["checks"]),"bytes":len(encode(p)),"seconds":elapsed,"paths":[x["path"] for x in p["source"]],"loss":diagnose(p,c["checks"],pool,files),"receipts":rec})
    result={"case":c["id"],"repo":c["repo"],"revision":c["rev"],"checks":c["checks"],"question":c["question"],"eligible_files":len(files),"source_bytes":total,"graph_returncode":r.returncode,"graph_seconds":graph_seconds,"index_seconds":index_seconds,"relation_counts":counts,"rank8":idx[0][:8],"related8":paths,"route":mode,"neighbors":neighbors,"rows":rows}
    dump(o/"result.json",result)
    print(json.dumps({"case":c["id"],"route":mode,"rank8":idx[0][:8],"related8":paths,"rows":[{"arm":r["arm"],"budget":r["budget"],"hits":len(r["hits"]),"bytes":r["bytes"]} for r in rows]}))
if __name__=="__main__":main()
