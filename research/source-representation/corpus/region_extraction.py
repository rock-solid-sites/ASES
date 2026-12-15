"""Separate candidate ranking, region choice, and packet admission.
Python AST spans are syntactic definitions, not resolved semantics.
Other languages use explicit lexical windows only. No target execution.
"""
import ast,collections,math,re
from pathlib import Path
from discover import rank,terms
from fusion import graph_anchors,contiguous,encode,verify,hits
from run import norm
CONTEXT={"docs","doc","tests","test","examples","example","fixtures","demos","demo","specs","__tests__",".github",".agents","benchmarks"}
CONFIG={".md",".mdx",".json",".yaml",".yml",".toml"}
def contextual(p):
    return bool(set(p.casefold().split("/"))&CONTEXT) or Path(p).suffix in CONFIG or Path(p).name.startswith("test_") or ".test." in p or ".spec." in p
def words(s):
    # Small deterministic morphological normalization, not a synonym model.
    out=[]
    for t in terms(s):
        for ending in ("ization","ation","tion","ment","ing","ed","er"):
            if len(t)-len(ending)>=4 and t.endswith(ending):
                t=t[:-len(ending)];break
        out.append(t)
    return out
def definitions(p,lines):
    if not p.endswith(".py"):return [],"window"
    try:t=ast.parse("\n".join(lines))
    except (SyntaxError,ValueError,RecursionError):return [],"python-parse-failed"
    rows=[]
    for x in ast.walk(t):
        if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)):
            a=min([x.lineno]+[y.lineno for y in x.decorator_list])-1
            b=x.end_lineno
            if b and 0<=a<b<=len(lines):rows.append((a,b,x.name))
    return sorted(rows),"python-ast"
def index(files,question,explore):
    anchors,audit=graph_anchors(explore,files)
    q=set(words(question))
    features={p:[set(words(l)) for l in f["lines"]] for p,f in files.items()}
    doc={p:collections.Counter(t for row in fs for t in row) for p,fs in features.items()}
    df=collections.Counter(t for p,d in doc.items() for t in q if t in d)
    n=len(files);idf={t:math.log(1+(n-df[t]+.5)/(df[t]+.5)) for t in q}
    avg=sum(sum(d.values()) for d in doc.values())/max(1,n)
    defs={p:definitions(p,f["lines"]) for p,f in files.items()}
    scores={}
    for p,d in doc.items():
        name=set(words(p))
        sig=set(words(" ".join(x[2] for x in defs[p][0])))
        # Bounded, non-oracle signals: source rank, names, definition identifiers,
        # local co-occurrence, verified graph presence. Penalize context paths.
        score=sum(idf[t]*d[t]*2.2/(d[t]+1.2*(.25+.75*sum(d.values())/max(1,avg))) for t in q if d[t])
        score+=1.5*sum(idf[t] for t in q&name)+.6*sum(idf[t] for t in q&sig)
        best=max((sum(idf[t] for t in q&set().union(*features[p][max(0,i-8):i+9])) for i,r in enumerate(features[p]) if r&q),default=0)
        score+=.45*best
        if p in anchors and score>0:score*=1.15
        if contextual(p):score*=.4
        if score>0:scores[p]=score
    ranked=sorted(scores,key=lambda p:(-scores[p],p))
    return ranked,features,defs,anchors,audit,q,idf
def project(files,question,repo,rev,idx,paths,budget,mode,allocation='fair'):
    ranked,features,defs,anchors,audit,q,idf=idx
    packet={"repository":repo,"revision":rev,"question":question,"scope":{"eligible_files":len(files),"complete_repository":False,"graph_verified_lines":audit["verified_numbered_lines"],"graph_mismatches":audit["rejected_line_mismatch"]},"source":[],"omitted_candidates":[],"evidence_rule":"Only supplied contiguous source spans are evidence. Missing lines are unknown. Python definitions are syntactic; other languages use lexical windows."}
    selected={};records={};options={};receipts=[]
    def add(p,inds,cap):
        f=files[p];old=selected.get(p,set());new=old|inds
        if old==new:return False
        fresh=p not in records
        if fresh:
            rec={"path":p,"sha256":f["sha256"],"total_lines":len(f["lines"]),"complete":False,"spans":[]}
            records[p]=rec;packet["source"].append(rec)
        rec=records[p];rec["spans"]=contiguous(f["lines"],new);rec["complete"]=len(new)==len(f["lines"])
        if len(encode(packet))<=cap:
            selected[p]=new;return True
        if fresh:packet["source"].pop();del records[p]
        else:rec["spans"]=contiguous(f["lines"],old);rec["complete"]=len(old)==len(f["lines"])
        return False
    for p in paths:
        fs=features[p];n=len(fs);g=anchors.get(p,set());bounds=defs[p][0]
        regions={}
        for i,row in enumerate(fs):
            if not row&q and i not in g:continue
            a=max(0,i-8);b=min(n,a+24);a=max(0,b-24)
            ft=set().union(*fs[a:b])&q
            score=sum(idf[t] for t in ft)+.4*sum(idf[t] for t in row&q)
            if i in g:score+=.25
            regions[(a,b,"window")]=max(score,regions.get((a,b,"window"),0))
            if mode=="definition":
                containing=[(x,y,name) for x,y,name in bounds if x<=i<y and y-x<=120]
                if containing:
                    x,y,name=min(containing,key=lambda t:t[1]-t[0])
                    dt=set().union(*fs[x:y])&q
                    ds=sum(idf[t] for t in dt)+.4*sum(idf[t] for t in set(words(name))&q)+.1
                    regions[(x,y,"definition")]=max(ds,regions.get((x,y,"definition"),0))
        if mode=="definition" and n<=120 and n:
            ft=set().union(*fs)&q
            if ft:regions[(0,n,"whole-file")]=sum(idf[t] for t in ft)+.05
        opts=[(score,a,b,kind) for (a,b,kind),score in regions.items()]
        options[p]=sorted(opts,key=lambda x:(-x[0],0 if x[3]=="definition" else 1,x[1],x[2]))[:128]
    # Exact same candidate order and byte allocator in both modes.
    # First give each candidate one relevant region, then allocate remaining
    # space to new evidence. A too-large definition can fall back to windows.
    if allocation=="focus" and paths:
        p=paths[0]
        cap=int(budget*.60)
        n=len(files[p]["lines"])
        if n and add(p,set(range(n)),cap):
            receipts.append({"path":p,"start":1,"end":n,"kind":"focused-whole-file"})
        else:
            for score,a,b,kind in options[p]:
                inds=set(range(a,b))
                if len(inds-selected.get(p,set()))>=max(3,len(inds)//4) and add(p,inds,cap):
                    receipts.append({"path":p,"start":a+1,"end":b,"kind":kind})
    for j,p in enumerate(paths):
        cap=min(budget-384,len(encode(packet))+max(700,(budget-384-len(encode(packet)))//max(1,len(paths)-j)))
        if allocation=='focus' and j==0 and p in selected:continue
        for score,a,b,kind in options[p]:
            if add(p,set(range(a,b)),cap):
                receipts.append({"path":p,"start":a+1,"end":b,"kind":kind});break
    for k in range(12):
        changed=False
        for p in paths:
            old=selected.get(p,set())
            for score,a,b,kind in options[p]:
                inds=set(range(a,b));novel=inds-old
                if len(novel)<max(3,len(inds)//4):continue
                if add(p,inds,budget-384):
                    receipts.append({"path":p,"start":a+1,"end":b,"kind":kind});changed=True;break
        if not changed:break
    packet["omitted_candidates"]=[p for p in paths if p not in selected][:6]
    while len(encode(packet))>budget and packet["omitted_candidates"]:packet["omitted_candidates"].pop()
    assert len(encode(packet))<=budget
    verify(packet,files)
    return packet,receipts
def diagnose(packet,checks,candidates,files):
    selected={r["path"] for r in packet["source"]}
    found=set(hits(packet,checks));rows=[]
    for i,(p,s) in enumerate(checks):
        assert p in files and norm(s) in norm("\n".join(files[p]["lines"]))
        state="covered" if i in found else "candidate-miss" if p not in candidates else "file-not-admitted" if p not in selected else "region-miss"
        rows.append({"check":i,"path":p,"state":state})
    return rows
