"""Static source import adjacency, not resolved calls or runtime semantics."""
import ast,collections,json,posixpath,re
from pathlib import PurePosixPath as P
from region_extraction import words,contextual
def candidates(files,module,path,level=0):
    parts=module.replace(".","/")
    if level:
        root=P(path).parent
        for _ in range(level-1):root=root.parent
        stem=str(root/parts)
        return [p for p in (stem+".py",stem+"/__init__.py") if p in files]
    wanted=[parts+".py",parts+"/__init__.py"]
    return [p for p in files if any(p==w or p.endswith("/"+w) for w in wanted)]
def ts_candidates(files,path,mod):
    if mod.startswith("."):stem=posixpath.normpath(posixpath.join(posixpath.dirname(path),mod))
    elif mod.startswith("@/"):
        try:
            cfg=json.loads("\n".join(files["tsconfig.json"]["lines"]))
            if cfg["compilerOptions"]["paths"]["@/*"]!=["./*"]:return []
        except (KeyError,ValueError,TypeError):return []
        stem=mod[2:]
    else:return []
    if stem.startswith("../") or stem.startswith("/"):return []
    opts=[stem]+[stem+e for e in (".ts",".tsx",".js",".mjs")]+[stem+"/index"+e for e in (".ts",".tsx",".js",".mjs")]
    return sorted({p for p in opts if p in files})
def imports(files):
    edges=[];counts=collections.Counter()
    for path,f in files.items():
        lines=f["lines"];src="\n".join(lines);raw=[]
        if path.endswith(".py"):
            try:tree=ast.parse(src)
            except (SyntaxError,ValueError,RecursionError):counts["python_parse_failed"]+=1;continue
            for n in ast.walk(tree):
                if isinstance(n,ast.ImportFrom):
                    module=n.module or ""
                    if not module and n.level:
                        for a in n.names:raw.append((n.lineno,n.end_lineno,a.name,[a.asname or a.name],candidates(files,a.name,path,n.level),"python-relative"))
                    else:raw.append((n.lineno,n.end_lineno,"."*n.level+module,[a.asname or a.name for a in n.names if a.name!="*"],candidates(files,module,path,n.level),"python-relative" if n.level else "python-unique-suffix"))
                elif isinstance(n,ast.Import):
                    for a in n.names:raw.append((n.lineno,n.end_lineno,a.name,[a.asname or a.name.split(".")[0]],candidates(files,a.name,path),"python-unique-suffix"))
        elif path.endswith((".ts",".tsx",".js",".mjs")):
            # Single-line static import candidate; not a parser.
            for m in re.finditer(r"""(?m)^[ \t]*import[ \t]+([^;\n]+?)[ \t]+from[ \t]+["']([^"'\n]+)["']""",src):
                if m.group(1).startswith("type "):continue
                names=[x for x in re.findall(r"[A-Za-z_$][\w$]*",m.group(1)) if x not in ("as","type")]
                a=src.count("\n",0,m.start())+1;b=src.count("\n",0,m.end())+1
                raw.append((a,b,m.group(2),names,ts_candidates(files,path,m.group(2)),"ts-static-import-candidate"))
        for a,b,mod,names,targets,kind in raw:
            if len(targets)!=1:counts["ambiguous" if targets else "unresolved"]+=1;continue
            target=targets[0]
            if path==target:continue
            refs=[]
            if names:
                pat=re.compile(r"\b(?:"+"|".join(re.escape(n) for n in names)+r")\b")
                refs=[i+1 for i,l in enumerate(lines) if not a<=i+1<=b and pat.search(l)][:128]
            edges.append({"from":path,"to":target,"start":a,"end":b,"text":"\n".join(lines[a-1:b]),"module":mod,"names":names,"references":refs,"kind":kind})
            counts[kind]+=1
    return edges,dict(counts)
def route(files,question,idx,edges):
    ranked,features,defs,anchors,audit,q,idf=idx
    if not ranked:return [],"focus",[]
    root=ranked[0];rank={p:i+1 for i,p in enumerate(ranked)};connected={}
    for e in edges:
        if root not in (e["from"],e["to"]):continue
        other=e["to"] if root==e["from"] else e["from"]
        if contextual(other) or rank.get(other,999)>32 or not e["references"]:continue
        fs=features[e["from"]];near=set()
        for r in e["references"]:near|=set().union(*fs[max(0,r-3):min(len(fs),r+2)])&q
        matched=set(words(" ".join(e["names"])+" "+e["module"]))&q
        score=(sum(idf[t] for t in near)+1.5*sum(idf[t] for t in matched))/(1+rank.get(other,999)/8)
        if score>0 and (other not in connected or connected[other][0]<score):connected[other]=(score,e)
    neighbors=sorted(connected,key=lambda p:(-connected[p][0],rank[p],p))[:3]
    mode="fair" if any(rank[p]<=8 for p in neighbors) else "focus"
    paths=list(dict.fromkeys([root]+neighbors+ranked))[:8]
    return paths,mode,[{"path":p,"score":connected[p][0],"rank":rank[p],"edge":connected[p][1]} for p in neighbors]
