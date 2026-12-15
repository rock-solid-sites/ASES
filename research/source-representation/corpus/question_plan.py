"""Question-first planner and fair-budget multi-obligation projection."""
import json,math,re,collections
from discover import terms
from fusion import encode,verify,contiguous,graph_anchors
from fusion_v3 import fused
from discovery_session import parse
def plan_prompt(question):
    return ("Decompose this source-code investigation question into 2-5 distinct evidence search queries. "
    "You do not have source code. Preserve every requested behavior, separate inbound versus outbound boundaries when relevant, and avoid inventing file names, identifiers or extra tasks. "
    "Each query should be a short implementation-oriented search phrase, with synonyms only if helpful. "
    "Return only a JSON array of strings, each 8-180 characters. For a single obligation return one query. Question:\n"+question)
def admit(obj):
    if not isinstance(obj,list) or not 1<=len(obj)<=5 or not all(isinstance(x,str) and 8<=len(x.strip())<=180 and terms(x) for x in obj):return None
    qs=[x.strip() for x in obj]
    return qs if len(set(q.casefold() for q in qs))==len(qs) else None
def split(question):
    # Mechanical comparison, not a semantic parser. Split comma/semicolon and
    # sentence boundaries, retaining small fragments only when meaningful.
    qs=[p.strip(" ?.;") for p in re.split(r"[,;?]+",question)]
    qs=[p for p in qs if len(p)>=8 and terms(p)]
    return qs[:5] or [question]
def contextual(p):
    return bool(set(p.casefold().split("/"))&{"docs","doc","tests","test","examples","example","fixtures","demo","demos","specs"}) or p.endswith((".md",".mdx")) or ".test." in p or ".spec." in p or p.rsplit("/",1)[-1].startswith("test_")
def project(files,question,repo,rev,explore,queries,budget):
    if not 1<=len(queries)<=5:raise ValueError("query cap")
    anchors,audit=graph_anchors(explore,files)
    features={p:[set(terms(l)) for l in f["lines"]] for p,f in files.items()}
    paths={p:set(terms(p)) for p in files}
    df=collections.Counter(t for p,fs in features.items() for t in (set().union(*fs)|paths[p]))
    packet={"repository":repo,"revision":rev,"question":question,"scope":{"eligible_files":len(files),"complete_repository":False,"graph_verified_lines":audit["verified_numbered_lines"],"graph_mismatches":audit["rejected_line_mismatch"]},"source":[],"omitted_candidates":[],"evidence_rule":"Only supplied source spans are program evidence. Omitted evidence is unknown."}
    selected={};records={};candidates=[];stats=[]
    def add(p,indices,cap):
        prior=selected.get(p,set());new=prior|indices
        if new==prior:return False
        f=files[p];r=records.get(p);fresh=r is None
        if fresh:
            r={"path":p,"sha256":f["sha256"],"total_lines":len(f["lines"]),"complete":False,"spans":[]}
            records[p]=r;packet["source"].append(r)
        r["spans"]=contiguous(f["lines"],new);r["complete"]=len(new)==len(f["lines"])
        if len(encode(packet))<=cap:
            selected[p]=new;return True
        if fresh:packet["source"].pop();del records[p]
        else:r["spans"]=contiguous(f["lines"],prior);r["complete"]=len(prior)==len(f["lines"])
        return False
    n=len(files)
    for query in queries:
        q=set(terms(query));idf={t:math.log(1+(n-df[t]+.5)/(df[t]+.5)) for t in q}
        ranked=[]
        for p,fs in features.items():
            if not fs:continue
            # Source-only windows, with verified graph anchors as a bounded tie-break.
            for i,row in enumerate(fs):
                if not row&q:continue
                a=max(0,i-9);b=min(len(fs),a+24);a=max(0,b-24)
                ft=set().union(*fs[a:b])&q
                score=sum(idf[t] for t in ft)+.35*sum(idf[t] for t in row&q)+.5*sum(idf[t] for t in paths[p]&q)
                score*=.55 if contextual(p) else 1
                score*=1.10 if any(k in anchors.get(p,set()) for k in range(a,b)) else 1
                ranked.append((score,p,a,b))
        # Deduplicate same windows, keep highest score.
        unique={}
        for s,p,a,b in ranked:unique[(p,a,b)]=max(s,unique.get((p,a,b),0))
        ranked=sorted([(s,p,a,b) for (p,a,b),s in unique.items()],key=lambda x:(-x[0],x[1],x[2]))[:64]
        candidates.append(ranked)
    # Each obligation receives a share, then round-robin use of residual budget.
    # Avoid repeated overlapping windows by assessing newly included lines.
    used=[set() for _ in queries]
    for j,ranked in enumerate(candidates):
        start=len(encode(packet));cap=min(budget-384,start+max(0,(budget-384-start)//(len(queries)-j)))
        paths_seen=set();adds=0
        for score,p,a,b in ranked:
            if p in paths_seen:continue
            indices=set(range(a,b))
            if add(p,indices,cap):paths_seen.add(p);used[j].add((p,a,b));adds+=1
            if adds>=3:break
        stats.append({"query":queries[j],"first_pass_windows":adds})
    for k in range(3):
        for j,ranked in enumerate(candidates):
            for score,p,a,b in ranked:
                if (p,a,b) in used[j]:continue
                inds=set(range(a,b));old=selected.get(p,set())
                if len(inds-old)<max(4,len(inds)//3):continue
                if add(p,inds,budget-384):used[j].add((p,a,b));break
    packet["omitted_candidates"]=list(dict.fromkeys(p for ranked in candidates for _,p,a,b in ranked if p not in selected))[:6]
    while len(encode(packet))>budget and packet["omitted_candidates"]:packet["omitted_candidates"].pop()
    assert len(encode(packet))<=budget
    verify(packet,files)
    return packet,{"facets":stats,"windows":sum(len(x) for x in used)}
