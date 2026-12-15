"""Exploratory seed-conditioned relation projection.
Only exact source spans are evidence; import/reference links remain candidates.
No check data enters selection.
"""
import copy,re,time
from region_extraction import project,words
from question_portfolio import merge
from fusion import encode,verify,contiguous
def bridge_packet(seed,files,idx,edges,budget):
    root=seed["source"][0]["path"] if seed["source"] else None
    ranked,features,defs,anchors,audit,q,idf=idx
    p=copy.deepcopy(seed);p["source"]=[];p["omitted_candidates"]=[]
    if not root:return p,[]
    visible={i for r in seed["source"] if r["path"]==root for s in r["spans"] for i in range(s["start"],s["end"]+1)}
    roottext="\n".join(files[root]["lines"][i-1] for i in sorted(visible))
    rootdefs={name for a,b,name in defs[root][0] if any(a<i<=b for i in visible)}
    rank={p:i+1 for i,p in enumerate(ranked)}
    options=[]
    for edge in edges:
        if root not in (edge["from"],edge["to"]):continue
        outgoing=edge["from"]==root;other=edge["to"] if outgoing else edge["from"]
        if rank.get(other,999)>32:continue
        names=edge["names"]
        if not names:continue
        refs=set(edge["references"])
        if outgoing:
            if not refs&visible:continue
            # Match source declarations only. If not known, use lexical name
            # occurrences as candidates, not a resolved definition.
            bounds=[(a,b) for a,b,name in defs[other][0] if name in names]
            if not bounds:
                pat=re.compile(r"\b(?:"+"|".join(map(re.escape,names))+r")\b")
                bounds=[(max(0,i-4),min(len(files[other]["lines"]),i+20)) for i,l in enumerate(files[other]["lines"]) if pat.search(l)][:32]
        else:
            # Relevant inbound use: the root declaration name is in the
            # selected source or its syntactically enclosing function.
            if not any(n in rootdefs or re.search(r"\b"+re.escape(n)+r"\b",roottext) for n in names):continue
            bounds=[]
            for r in sorted(refs):
                ds=[(a,b) for a,b,n in defs[other][0] if a<r<=b and b-a<=80]
                bounds.append(min(ds,key=lambda t:t[1]-t[0]) if ds else (max(0,r-9),min(len(files[other]["lines"]),r+15)))
        for a,b in set(bounds):
            if b-a>120:b=a+120
            fs=features[other][a:b]
            near=set().union(*fs)&q if fs else set()
            score=sum(idf[t] for t in near)+.5*sum(idf[t] for t in set(words(" ".join(names)))&q)
            if score>0:options.append((score/(1+rank[other]/8),other,a,b,edge))
    selected={};by={};receipts=[];seen=set()
    for score,other,a,b,e in sorted(options,key=lambda x:(-x[0],x[1],x[2],x[3])):
        if len(receipts)>=6:break
        if other not in seen and len(seen)>=3:continue
        old=selected.get(other,set());new=old|set(range(a,b))
        if len(new-old)<max(3,(b-a)//4):continue
        f=files[other];fresh=other not in by
        if fresh:
            rec={"path":other,"sha256":f["sha256"],"total_lines":len(f["lines"]),"complete":False,"spans":[]};by[other]=rec;p["source"].append(rec)
        rec=by[other];rec["spans"]=contiguous(f["lines"],new);rec["complete"]=len(new)==len(f["lines"])
        if len(encode(p))<=budget:
            selected[other]=new;seen.add(other);receipts.append({"path":other,"start":a+1,"end":b,"edge":e,"score":score})
        elif fresh:p["source"].pop();del by[other]
        else:rec["spans"]=contiguous(f["lines"],old);rec["complete"]=len(old)==len(f["lines"])
    verify(p,files)
    return p,receipts
def variants(files,question,repo,rev,idx,edges,budget,base):
    # Matched seed and fill. Both variants preserve the same root packet.
    seed,_=project(files,question,repo,rev,idx,idx[0][:1],int(.60*budget),"definition","fair")
    control,_=merge(seed,base,files,budget)
    extra,receipts=bridge_packet(seed,files,idx,edges,max(1200,int(.28*budget)))
    stage,audit=merge(seed,extra,files,int(.84*budget))
    linked,_=merge(stage,base,files,budget)
    return seed,control,linked,receipts,audit
