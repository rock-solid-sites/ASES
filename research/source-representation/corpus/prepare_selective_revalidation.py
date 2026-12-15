"""Scoped static claim retention; explicit claim-specific dependency scope, not general closure proof."""
import ast,hashlib,json,pathlib,shutil,sys,time,difflib
from prepare_applicability_history import fetch
P=pathlib.Path;S=json.loads((P(__file__).parent/"selective-revalidation-cases.json").read_text())
def digest(x):return hashlib.sha256(x.encode()).hexdigest()
def norm(n):return ast.dump(n,include_attributes=False)
def index(text):
    tree=ast.parse(text);idx={}
    def put(k,n):
        if k in idx:raise ValueError("duplicate:"+k)
        idx[k]=n
    for n in tree.body:
        if isinstance(n,ast.ClassDef):
            for a in n.body:
                if isinstance(a,(ast.FunctionDef,ast.AsyncFunctionDef)):put(n.name+"."+a.name,a)
                if isinstance(a,ast.AnnAssign) and isinstance(a.target,ast.Name):put(n.name+"."+a.target.id,a)
                if isinstance(a,ast.Assign):
                    for t in a.targets:
                        if isinstance(t,ast.Name):put(n.name+"."+t.id,a)
        elif isinstance(n,ast.ImportFrom):
            for a in n.names:put("@import:"+(a.asname or a.name),ast.ImportFrom(module=n.module,names=[a],level=n.level))
        elif isinstance(n,ast.Import):
            for a in n.names:put("@import:"+(a.asname or a.name.split(".")[0]),ast.Import(names=[a]))
    return idx
def body(n):
    # Only for narrowly scoped executable statement obligations. Do not use
    # this projection to certify annotation, docstring or decorator behavior.
    if not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):return norm(n)
    a=n.body
    if a and isinstance(a[0],ast.Expr) and isinstance(a[0].value,ast.Constant) and isinstance(a[0].value.value,str):a=a[1:]
    return "\n".join(norm(x) for x in a)
def signature(n):
    if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):return norm(n.args)+"\n"+str([norm(x) for x in n.decorator_list])
    return norm(n)
def fingerprint(idx,keys,mode):
    if mode=="method-only":keys=[k for k in keys if not k.startswith("@import:")]
    # Claim-scoped body projection retains argument signatures and decorators.
    # Annotation changes therefore still trigger revalidation; only doc text
    # and formatting ignored; explicit import binding retained.
    return digest("\n".join(k+"\n"+(body(idx[k])+"\n"+signature(idx[k]) if mode=="scoped" else norm(idx[k])) for k in keys))
def evidence(idx,keys):
    return "\n\n".join(k+"\n"+ast.unparse(idx[k]) for k in keys)
def main():
    o=P(sys.argv[1]).resolve();o.mkdir(parents=True,exist_ok=False);data={};meta={}
    for h,c in S["sources"].items():
        for i,v in enumerate(c["revs"]):
            key=h+str(i);root=o/("git-"+key);raw,oid=fetch(c["repo"],v,c["path"],root);shutil.rmtree(root)
            text=raw.decode();data[key]=text;meta[key]={"repo":c["repo"],"rev":v,"path":c["path"],"blob":oid,"sha256":hashlib.sha256(raw).hexdigest()}
            (o/(key+".txt")).write_bytes(raw)
    for m in S["mutations"]:
        base=m["h"]+str(m["base"]);text=data[base];assert text.count(m["old"])==1,m["id"]
        data[m["id"]]=text.replace(m["old"],m["new"]);meta[m["id"]]={"synthetic":True,"base":base,"sha256":digest(data[m["id"]])}
        (o/(m["id"]+".txt")).write_text(data[m["id"]])
    st=time.perf_counter_ns();indices={k:index(v) for k,v in data.items()};parse_ns=time.perf_counter_ns()-st
    rows=[]
    for c in S["claims"]:
        h=c["h"];keys=c["nodes"];pairs=[(h+str(i-1),h+str(i),c["truth"][i-1],c["truth"][i],str(i),"real") for i in range(1,len(c["truth"]))]
        for m in S["mutations"]:
            if m["h"]==h:
                before=c["truth"][m["base"]];after=False if c["id"] in m["false_claims"] else before
                pairs.append((h+str(m["base"]),m["id"],before,after,m["id"],"synthetic"))
        for a,b,old,new,suffix,kind in pairs:
            i,j=indices[a],indices[b];before=evidence(i,keys);after=evidence(j,keys)
            delta="\n".join(difflib.unified_diff(before.splitlines(),after.splitlines(),fromfile="previous evidence",tofile="current evidence",lineterm="",n=3))
            gates={"file":digest(data[a])==digest(data[b]),**{m:fingerprint(i,keys,m)==fingerprint(j,keys,m) for m in ("method-only","exact","scoped")}}
            # Prior qualified result is assumed; not learned from current model output.
            task=c["claim"];p="Claim: "+task+"\nOrdinary source-level interpretation only. Return TRUE if current source supports it, FALSE if contradicted, UNKNOWN if evidence insufficient."
            direct=p+"\nCURRENT SCOPED SOURCE:\n"+after
            review=p+"\nPrior independently qualified truth: "+("TRUE" if old else "FALSE")+"\nPrior scoped evidence:\n"+before+"\nExact evidence diff (apply to prior):\n"+(delta or "(no change)")
            # A compact projection shows only changed evidence plus unchanged
            # unit identities, not prior raw text. Cannot prove arbitrary
            # semantic sufficiency; model must abstain if missing context.
            changed=[k for k in keys if norm(i[k])!=norm(j[k])]
            compact=p+"\nPrior independently qualified truth: "+("TRUE" if old else "FALSE")+"\nUnchanged evidence units: "+json.dumps([k for k in keys if k not in changed])+"\nChanged evidence units (old/new exact AST-rendered source):\n"+("\n\n".join(k+"\nOLD:\n"+ast.unparse(i[k])+"\nNEW:\n"+ast.unparse(j[k]) for k in changed) or "(none)")
            rows.append({"id":c["id"]+"@"+suffix,"claim":task,"nodes":keys,"old":old,"new":new,"old_source":a,"new_source":b,"kind":kind,"gates":gates,"direct":direct,"delta":review,"compact":compact,"changed":changed})
    assert all(r["gates"]["exact"] is False for r in rows if r["old"]!=r["new"])
    assert all(r["gates"]["scoped"] is False for r in rows if r["old"]!=r["new"])
    assert any(r["gates"]["method-only"] and r["old"]!=r["new"] for r in rows)
    panel=[next(r for r in rows if r["id"]==k) for k in S["review_panel"]]
    (o/"prepared.json").write_text(json.dumps({"spec":S,"sources":meta,"rows":rows,"panel":panel,"parse_ns":parse_ns},ensure_ascii=False,indent=2))
    print(json.dumps({"n":len(rows),"real":sum(r["kind"]=="real" for r in rows),"changed_truth":sum(r["old"]!=r["new"] for r in rows),"gates":{g:{"reuse":sum(r["gates"][g] for r in rows),"false_reuse":sum(r["gates"][g] and r["old"]!=r["new"] for r in rows)} for g in rows[0]["gates"]},"panel":[{"id":r["id"],"truth":r["new"],"bytes":[len(r[x].encode()) for x in ("direct","delta","compact")]} for r in panel]},indent=2))
if __name__=="__main__":main()
