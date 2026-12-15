"""Filename-blind holdout; frozen v3 selection, separate oracle checks."""
import argparse,json,os,shutil,subprocess,time
from discover import source,select as lexical_select,P,HERE
from fusion import encode,verify,hits,graph_anchors,contiguous
from fusion_v3 import fused,render
from run import dump,norm
def main():
    p=argparse.ArgumentParser();p.add_argument("--case",required=True);p.add_argument("--worker",required=True);p.add_argument("--out",required=True);a=p.parse_args()
    c=next(x for x in json.loads((HERE/"fusion-holdout-cases.json").read_text()) if x["id"]==a.case)
    o=P(a.out).resolve();o.mkdir(parents=True,exist_ok=False)
    inv,files,total=source(c["repo"],c["rev"],o/"source.git");shutil.rmtree(o/"source.git")
    baseline=o/"baseline";e=dict(os.environ,B2_CACHE_ENABLED="false",CODEGRAPH_RESULT_DIR=str(baseline))
    ops=[{"op":"status"},{"op":"explore","question":c["question"],"max_files":8}]
    t=time.perf_counter();r=subprocess.run(["bash",str(P(a.worker)/".github/scripts/codegraph-public-explore.sh"),c["repo"],"codegraph-v1\n"+json.dumps({"requests":ops}),c["rev"]],env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=300);graph_seconds=time.perf_counter()-t;(o/"baseline.log").write_bytes(r.stdout)
    receipts=json.loads((baseline/"receipts.json").read_text()) if (baseline/"receipts.json").exists() else []
    explore="\n".join((baseline/x["stdout"]).read_text() for x in receipts if x["op"]=="explore")
    (o/"graph.txt").write_text(explore)
    packets={};reports=[]
    for budget in (8192,16384,32768):
        t=time.perf_counter();data,prior=lexical_select(files,c["question"],c["repo"],c["rev"],budget)
        packet,audit=fused(files,c["question"],c["repo"],c["rev"],explore,budget,prior);elapsed=time.perf_counter()-t
        packets[budget]=(prior,packet,audit,elapsed)
        (o/f"packet-{budget}.json").write_bytes(encode(packet));(o/f"prompt-{budget}.txt").write_text(render(packet))
    assert all(p in files and norm(s) in norm("\n".join(files[p]["lines"])) for p,s in c["checks"])
    anchors,ga=graph_anchors(explore,files)
    graph_packet={"source":[{"path":p,"spans":contiguous(files[p]["lines"],v)} for p,v in anchors.items()]}
    for budget,(prior,packet,audit,elapsed) in packets.items():
        lp={"source":[]}
        for rec in prior["files"]:
            idx={int(l.split("\t",1)[0])-1 for l in rec["numbered_lines"]}
            lp["source"].append({"path":rec["path"],"spans":contiguous(files[rec["path"]]["lines"],idx)})
        reports.append({"budget":budget,"lexical_hits":hits(lp,c["checks"]),"fused_hits":hits(packet,c["checks"]),"json_bytes":len(encode(packet)),"prompt_bytes":(o/f"prompt-{budget}.txt").stat().st_size,"projection_seconds":elapsed,**audit})
    # Retain exact content for the bounded interactive experiment; not a model prompt.
    dump(o/"source-store.json",{"repository":c["repo"],"revision":c["rev"],"files":files})
    report={"case":c["id"],"repo":c["repo"],"revision":c["rev"],"checks":c["checks"],"eligible_files":len(files),"bytes_read":total,"graph":{"returncode":r.returncode,"hits":hits(graph_packet,c["checks"]),"seconds":graph_seconds,**ga},"budgets":reports}
    dump(o/"result.json",report);print(json.dumps(report))
if __name__=="__main__":main()
