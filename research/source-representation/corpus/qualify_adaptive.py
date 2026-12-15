"""Qualification on 12 retained pinned source bundles, no model or index rebuild."""
import argparse,json,pathlib,time
from adaptive import load_bundle,project,node_coverage
from run import covers,dump
P=pathlib.Path;HERE=P(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);a=p.parse_args();out=P(a.out);out.mkdir(exist_ok=False)
    cases=[];results=[]
    for table,manifest,prefix in [("wave1.json","artifacts.tsv","corpus-"),("holdout.json","holdout-artifacts.tsv","holdout-")]:
        digests={n:h.removeprefix("sha256:") for _,h,n in (s.split("\t") for s in (HERE/"evidence"/manifest).read_text().splitlines())}
        for c in json.loads((HERE/table).read_text()):
            n=prefix+c["id"];old,raw,outputs,r=load_bundle(HERE/"evidence"/(n+".zip"),digests[n]);lines=raw.decode().splitlines()
            req={"repository":c["repo"],"revision":c["rev"],"file":c["file"],"question":c["question"],"terms":c["terms"]}
            tiers=[]
            for budget in (4096,8192,16384,32768,65536):
                t=time.perf_counter();data,packet=project(old,raw,outputs,dict(req,max_bytes=budget));elapsed=time.perf_counter()-t
                hits=covers("\n".join(s["text"] for s in packet["spans"]),c["checks"])
                assert len(data)<=budget
                (out/f"{n}-{budget}.json").write_bytes(data)
                tiers.append({"budget":budget,"bytes":len(data),"hits":hits,"selected_lines":packet["scope"]["selected_lines"],"full":packet["scope"]["complete"],"seconds":elapsed})
            prior=r.get("source_view_v2")
            if prior is None:
                import zipfile
                with zipfile.ZipFile(HERE/"evidence/reprojection-49432232889.zip") as z:
                    v=json.loads(z.read(c["id"]+".json"));prior={"hits":covers("\n".join(s["text"] for s in v["spans"]),c["checks"]),"bytes":len(z.read(c["id"]+".json"))}
            union=sorted(set(prior["hits"])|set(r["baseline"]["hits"]))
            results.append({"id":c["id"],"repo":c["repo"],"total":len(c["checks"]),"source_bytes":len(raw),"baseline_hits":r["baseline"]["hits"],"baseline_bytes":r["baseline"]["bytes"],"v1_hits":r["source_view"]["hits"],"v2_hits":prior["hits"],"union_hits":union,"union_bytes":r["baseline"]["bytes"]+prior["bytes"],"node_coverage":node_coverage(outputs.get("node",""),lines),"tiers":tiers})
    dump(out/"results.json",results)
    summary={"cases":len(results),"checks":sum(r["total"] for r in results),"union_hits":sum(len(r["union_hits"]) for r in results),"union_bytes":sum(r["union_bytes"] for r in results),"tiers":[{"budget":b,"hits":sum(len(t["hits"]) for r in results for t in r["tiers"] if t["budget"]==b),"bytes":sum(t["bytes"] for r in results for t in r["tiers"] if t["budget"]==b),"complete_files":sum(t["full"] for r in results for t in r["tiers"] if t["budget"]==b),"max_projection_seconds":max(t["seconds"] for r in results for t in r["tiers"] if t["budget"]==b)} for b in (4096,8192,16384,32768,65536)],"extractors_run":0}
    dump(out/"summary.json",summary);print(json.dumps(summary))
if __name__=="__main__":main()
