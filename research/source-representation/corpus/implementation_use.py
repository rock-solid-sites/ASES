"""Implementation-use candidates, not resolved calls. No target execution."""
import ast,collections,copy,re
from region_extraction import words,contextual
from question_portfolio import merge
from seed_locality import variants as broad
from fusion import encode,verify,contiguous
def masked(src):
    pat=r"""//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\x60(?:\\.|[^\x60\\])*\x60"""
    return re.sub(pat,lambda m:re.sub(r"[^\n]"," ",m.group()),src)
def py_symbols(lines):
    try:t=ast.parse("\n".join(lines))
    except (SyntaxError,ValueError,RecursionError):return {},[],set()
    ds=collections.defaultdict(list);calls=[];shadow=set()
    for n in ast.walk(t):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            a=min([n.lineno]+[x.lineno for x in n.decorator_list])-1
            ds[n.name].append((a,n.end_lineno));shadow.add(n.name)
        elif isinstance(n,ast.Name) and isinstance(n.ctx,(ast.Store,ast.Del)):shadow.add(n.id)
        elif isinstance(n,ast.arg):shadow.add(n.arg)
        elif isinstance(n,ast.ExceptHandler) and n.name:shadow.add(n.name)
        elif isinstance(n,ast.Call):
            f=n.func
            if isinstance(f,ast.Name):calls.append((f.id,f.id,n.lineno))
            elif isinstance(f,ast.Attribute) and isinstance(f.value,ast.Name):calls.append((f.value.id,f.attr,n.lineno))
    return dict(ds),calls,shadow
def ts_symbols(lines):
    # Not a TS parser: strings/comments masked, interpolation ignored.
    src=masked("\n".join(lines));ds=collections.defaultdict(list);calls=[];shadow=set()
    for i,l in enumerate(src.splitlines(),1):
        for m in re.finditer(r"\b(?:function|class|interface|type|const|let|var)\s+([A-Za-z_$][\w$]*)",l):shadow.add(m.group(1))
        m=re.match(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class)\s+([A-Za-z_$][\w$]*)\b",l)
        if not m:m=re.match(r"^\s*(?:export\s+)?const\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>",l)
        if m:ds[m.group(1)].append((i-1,min(len(lines),i+23)))
        if re.match(r"\s*(?:import|export\s+type|type|interface|(?:export\s+)?(?:async\s+)?function|class)\b",l):continue
        for m in re.finditer(r"(?<![\w$.])([A-Za-z_$][\w$]*)\s*\(",l):calls.append((m.group(1),m.group(1),i))
    return dict(ds),calls,shadow
def candidates(files,edges):
    symbols={};stats=collections.Counter();out=[]
    for path,f in files.items():
        if path.endswith(".py"):symbols[path]=py_symbols(f["lines"])
        elif path.endswith((".ts",".tsx",".js",".mjs")):symbols[path]=ts_symbols(f["lines"])
    for e in edges:
        if e["from"] not in symbols or e["to"] not in symbols:continue
        _,calls,shadow=symbols[e["from"]];defs,_,_=symbols[e["to"]];py=e["from"].endswith(".py")
        if re.search(r"\bas\b",e["text"]) or (not py and re.search(r"\btype\b",e["text"])):stats["ambiguous_import"]+=1;continue
        for binding,target,line in calls:
            if binding not in e["names"] or binding in shadow or e["start"]<=line<=e["end"]:continue
            if binding!=target and not (py and (e["text"].lstrip().startswith("import ") or e["text"].lstrip().startswith("from . import "))):continue
            decls=defs.get(target,[])
            if len(decls)!=1:stats["no_unique_declaration"]+=1;continue
            a,b=decls[0]
            out.append({**e,"binding":binding,"symbol":target,"call_line":line,"declaration":[a,b],"use_kind":"python-ast-call-candidate" if py else "ts-lexical-call-candidate"})
            stats[out[-1]["use_kind"]]+=1
    return out,dict(stats)
def packet(seed,files,idx,links,budget):
    ranked,features,defs,anchors,audit,q,idf=idx
    p=copy.deepcopy(seed);p["source"]=[];p["omitted_candidates"]=[]
    if not seed["source"]:return p,[]
    root=seed["source"][0]["path"];rank={p:i+1 for i,p in enumerate(ranked)}
    visible={i for r in seed["source"] if r["path"]==root for s in r["spans"] for i in range(s["start"]-1,s["end"])}
    options=[]
    for e in links:
        if root not in (e["from"],e["to"]):continue
        outgoing=e["from"]==root;other=e["to"] if outgoing else e["from"]
        if contextual(other) or rank.get(other,999)>32:continue
        da,db=e["declaration"];call=e["call_line"]-1
        if outgoing:
            if call not in visible:continue
            if db-da<=120:bounds=[(da,db)]
            else:bounds=[(max(da,i-8),min(db,i+16)) for i in range(da,db) if features[other][i]&q]
        else:
            if not any(da<=i<db for i in visible):continue
            ds=[(a,b) for a,b,n in defs[other][0] if a<=call<b and b-a<=80]
            bounds=[min(ds,key=lambda t:t[1]-t[0])] if ds else [(max(0,call-9),min(len(files[other]["lines"]),call+15))]
        for a,b in set(bounds):
            fs=features[other][a:b];near=set().union(*fs)&q if fs else set()
            score=sum(idf[t] for t in near)+.5*sum(idf[t] for t in set(words(e["symbol"]))&q)
            if score>0:options.append((score/(1+rank[other]/8),other,a,b,e))
    selected={};by={};receipts=[];seen=set()
    for score,other,a,b,e in sorted(options,key=lambda x:(-x[0],x[1],x[2],x[3],x[4]["call_line"])):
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
    verify(p,files);return p,receipts
def variants(files,question,repo,rev,idx,edges,links,budget,base):
    seed,control,prior,prior_rec,prior_audit=broad(files,question,repo,rev,idx,edges,budget,base)
    extra,rec=packet(seed,files,idx,links,max(1200,int(.28*budget)))
    stage,audit=merge(seed,extra,files,int(.84*budget))
    linked,_=merge(stage,base,files,budget)
    return {"focused":(base,[]),"seed-control":(control,[]),"broad-bridge":(prior,prior_rec),"use-bridge":(linked,rec)}
