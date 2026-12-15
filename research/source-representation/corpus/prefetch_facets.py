"""Test question-facet prefetch as a zero-inference comparator.
Heuristic is exploratory; cases have already been examined.
"""
import collections,json,math,re,time,zipfile
from pathlib import Path
from discovery_session import DiscoverySession,context,sha
from discover import terms
from fusion import encode,hits
from run import dump
HERE=Path(__file__).resolve().parent
root=HERE/"evidence/holdout-adaptive-20261215"
def facets(question):
    # Punctuation only; no oracle-derived terms, no LLM, no special cases.
    parts=[p.strip(" ?.;") for p in re.split(r",|;",question)]
    return [p for p in parts if terms(p) and len(p)<=240]
def choose(session):
    candidates=[]
    for q in facets(session.packet["question"]):
        ts=set(terms(q));n=len(session.files)
        idf={t:math.log(1+(n-session.df[t]+.5)/(session.df[t]+.5)) for t in ts}
        def strength(features):
            # Maximum weighted query term coverage in contiguous 32-line windows.
            if not features:return 0
            # Only inspect match anchors, not arbitrary window positions.
            best=0
            for i,f in enumerate(features):
                if not f&ts:continue
                a=max(0,i-9);b=min(len(features),a+32);a=max(0,b-32)
                seen=set().union(*features[a:b])&ts
                best=max(best,sum(idf[t] for t in seen))
            return best
        full=max((strength(rows)*(.55 if context(p) else 1) for p,rows in session.features.items()),default=0)
        observed=max((strength([set(terms(l)) for l in sp["text"].split("\n")])*(.55 if context(r["path"]) else 1) for r in session.packet["source"] for sp in r["spans"]),default=0)
        gap=max(0,1-observed/full) if full else 0
        candidates.append({"query":q,"full":full,"observed":observed,"gap":gap})
    # Fixed threshold: only extend if a better local window exists in the store.
    ranked=sorted(candidates,key=lambda x:-x["gap"])
    return [x["query"] for x in ranked[:2] if x["gap"]>.15],candidates
def main():
    reports=[]
    for row in (root/"artifacts.tsv").read_text().splitlines():
        _,h,name=row.split("\t");bundle=root/(name+".zip");assert sha(bundle.read_bytes())==h.removeprefix("sha256:")
        with zipfile.ZipFile(bundle) as z:
            store=json.loads(z.read("source-store.json"));initial=json.loads(z.read("packet-16384.json"));checks=json.loads(z.read("result.json"))["checks"]
        t=time.perf_counter();session=DiscoverySession(initial,store)
        qs,scored=choose(session)
        events=session.search(qs) if qs else []
        report={"case":name.removeprefix("fusion-holdout-"),"facets":scored,"queries":qs,"events":events,"initial_hits":hits(initial,checks),"final_hits":hits(session.packet,checks),"initial_bytes":len(encode(initial)),"final_bytes":len(encode(session.packet)),"seconds":time.perf_counter()-t,"checks":len(checks)}
        reports.append(report);print(json.dumps(report))
        dump(Path(report["case"]+"-prefetch.json"),session.packet)
    dump(Path("prefetch-report.json"),reports)
if __name__=="__main__":main()
