"""Compile candidate evidence units for model-authored, declarative verification contracts."""
import ast,hashlib,json,pathlib,shutil,sys
from prepare_applicability_history import fetch
P=pathlib.Path;S=json.loads((P(__file__).parent/"contract-acquisition-cases.json").read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def dump(x):return ast.dump(x,include_attributes=False)
def index(file,text):
    out={}
    def put(k,n,projection=None):
        key=file+":"+k
        if key not in S["catalogue"]:return
        if key in out:raise ValueError("duplicate "+key)
        out[key]={"source":ast.unparse(n),"full":sha(dump(n)),"body":sha(canon(projection)) if projection is not None else sha(dump(n))}
    def method(k,n):
        b=n.body
        if b and isinstance(b[0],ast.Expr) and isinstance(b[0].value,ast.Constant) and isinstance(b[0].value.value,str):b=b[1:]
        # Ignore annotations and docstrings only for declared statement claims.
        # Keep decorators, parameter kinds, names and default expressions.
        a=n.args;sig={"posonly":[x.arg for x in a.posonlyargs],"args":[x.arg for x in a.args],"kwonly":[x.arg for x in a.kwonlyargs],"vararg":a.vararg.arg if a.vararg else None,"kwarg":a.kwarg.arg if a.kwarg else None,"defaults":[dump(x) for x in a.defaults],"kw_defaults":[dump(x) if x else None for x in a.kw_defaults]}
        put(k,n,{"kind":type(n).__name__,"signature":sig,"decorators":[dump(x) for x in n.decorator_list],"body":[dump(x) for x in b]})
    for n in ast.parse(text).body:
        if isinstance(n,ast.ClassDef):
            put(n.name+"@bases",ast.ClassDef(name=n.name,bases=n.bases,keywords=n.keywords,body=[ast.Pass()],decorator_list=n.decorator_list,type_params=getattr(n,"type_params",[])))
            for m in n.body:
                if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)):method(n.name+"."+m.name,m)
        elif isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):method(n.name,n)
        elif isinstance(n,ast.ImportFrom):
            for a in n.names:put("@import:"+(a.asname or a.name),ast.ImportFrom(module=n.module,names=[a],level=n.level))
        elif isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name):put(t.id,n,{"value":dump(n.value),"target":t.id})
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name):
            put(n.target.id,n,{"value":dump(n.value) if n.value else None,"target":n.target.id})
    return out
def main():
    o=P(sys.argv[1]).resolve();o.mkdir(parents=True,exist_ok=False);texts={};meta={}
    for epoch in ("base","head"):
        texts[epoch]={};meta[epoch]={}
        for f in S["files"]:
            root=o/("git-"+epoch+"-"+f);raw,oid=fetch(S["repo"],S[epoch],"src/requests/"+f+".py",root);shutil.rmtree(root)
            texts[epoch][f]=raw.decode();meta[epoch][f]={"git_blob":oid,"sha256":hashlib.sha256(raw).hexdigest()}
    for m in S["mutations"]:
        d=dict(texts["head"]);f=m["file"];t=d[f];assert m["old"] in t,m["id"]
        if m.get("last"):
            a,b=t.rsplit(m["old"],1);d[f]=a+m["new"]+b
        else:
            assert t.count(m["old"])==1,m["id"];d[f]=t.replace(m["old"],m["new"])
        texts[m["id"]]=d
    idx={}
    for epoch,fs in texts.items():
        a={}
        for f,t in fs.items():a.update(index(f,t));(o/(epoch+"--"+f+".txt")).write_text(t)
        idx[epoch]={k:a[k] for k in S["catalogue"]}
    # The base source is the only authoring context. Gold required scopes and
    # held-out source never appear in the authoring prompt.
    catalog="\n\n".join(k+"\n"+idx["base"][k]["source"] for k in S["catalogue"])
    authors=[{"id":c["id"],"question":c["question"],"prompt":"Claim: "+c["question"]+"\nChoose the minimum complete set of evidence unit IDs whose unchanged declared source establishes this claim across revisions. Use mode body (ignore docstrings and annotations of methods; retain executable statements, parameter names/kinds/defaults and decorators), or full (exact AST). For literal/import/base declarations body retains declaration semantics. Return JSON {\"decision\":\"retain\",\"units\":[{\"id\":\"...\",\"mode\":\"body\"}]} or {\"decision\":\"defer\",\"units\":[]} if evidence cannot establish it. No arbitrary code. All units must come from this candidate catalogue:\n"+catalog} for c in S["claims"]]
    rows=[]
    for c in S["claims"]:
        if c.get("unknown"):continue
        for e in texts:
            if e=="base":continue
            m=next((x for x in S["mutations"] if x["id"]==e),None)
            truth=not (m and c["id"] in m["false"])
            # Source-aware direct reviewer sees exactly relevant frozen scope.
            prompt="Claim: "+c["question"]+"\nReturn TRUE if supported by this exact current source, FALSE if contradicted, UNKNOWN if insufficient. SOURCE:\n"+"\n\n".join(k+"\n"+idx[e][k]["source"] for k in c["required"])
            rows.append({"id":c["id"],"epoch":e,"truth":truth,"prompt":prompt,"file_unchanged":all(texts["base"][f]==texts[e][f] for f in S["files"]),"required_equal":all(idx["base"][k]["body"]==idx[e][k]["body"] for k in c["required"])})
    # Ensure each frozen negative exercises a relevant evidence unit.
    assert not any(r["required_equal"] and not r["truth"] for r in rows)
    panel=[next(r for r in rows if (r["id"],r["epoch"])==tuple(k)) for k in S["panel"]]
    (o/"prepared.json").write_text(json.dumps({"spec":S,"meta":meta,"index":idx,"authors":authors,"rows":rows,"panel":panel},ensure_ascii=False,indent=2))
    print(json.dumps({"units":len(S["catalogue"]),"rows":len(rows),"truth_changes":sum(not r["truth"] for r in rows),"guard_reuse":sum(r["required_equal"] for r in rows),"head":[{k:r[k] for k in ("id","truth","required_equal")} for r in rows if r["epoch"]=="head"],"author_bytes":[len(a["prompt"].encode()) for a in authors]}))
if __name__=="__main__":main()
