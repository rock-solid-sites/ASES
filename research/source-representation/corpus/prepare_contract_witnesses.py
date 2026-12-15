"""Finite statement witnesses for explicit source-level propositions. No target execution."""
import ast,copy,json,pathlib,sys,zipfile
P=pathlib.Path;D=P(sys.argv[1]);O=P(sys.argv[2]);O.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(D/"inputs.zip") as z:H=json.loads(z.read("prepared.json"))
S=json.loads((D/"witness-spec.json").read_text());I=H["index"]
def norm(n):return ast.dump(n,include_attributes=False)
def statements(s):return [norm(n) for n in ast.parse(s).body]
def node(src):return ast.parse(src).body[0]
def body(n):
    a=n.body
    if a and isinstance(a[0],ast.Expr) and isinstance(a[0].value,ast.Constant) and isinstance(a[0].value.value,str):a=a[1:]
    return a
atoms=[]
for k,v in I["base"].items():
    n=node(v["source"])
    if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
        for t in body(n):atoms.append({"unit":k,"kind":"top","text":ast.unparse(t),"pattern":norm(t)})
        for t in ast.walk(n):
            if isinstance(t,ast.For) and isinstance(t.target,ast.Name):
                atoms.append({"unit":k,"kind":"loop","target":t.target.id,"texts":[ast.unparse(x) for x in t.body],"pattern":[norm(x) for x in t.body]})
    else:atoms.append({"unit":k,"kind":"decl","text":v["source"],"pattern":v["body"]})
for i,a in enumerate(atoms):a["id"]="a"+str(i+1)
def find(req):
    cand=[a for a in atoms if a["unit"]==req["unit"] and a["kind"]==req["kind"]]
    if req["kind"]=="top":cand=[a for a in cand if [a["pattern"]]==statements(req["text"])]
    if req["kind"]=="loop":cand=[a for a in cand if a["target"]==req["target"] and a["pattern"]==statements("\n".join(req["texts"]))]
    assert len(cand)==1,(req,cand);return cand[0]["id"]
required={k:[find(a) for a in v] for k,v in S["requirements"].items()}
order=[find({"unit":"sessions:Session.send","kind":"top","text":s}) for s in S["order"]]
# Additional synthetic source-unit controls, not upstream snapshots.
for m in S["extra_controls"]:
    e=copy.deepcopy(I["head"]);id=m["id"]
    if id=="dispatch-order":
        k="sessions:Session.send";n=node(e[k]["source"]);a=statements(S["order"][2])[0];b=statements(S["order"][3])[0]
        i=next(i for i,x in enumerate(n.body) if norm(x)==a);j=next(i for i,x in enumerate(n.body) if norm(x)==b);assert i<j
        n.body[i],n.body[j]=n.body[j],n.body[i];e[k]["source"]=ast.unparse(n)
    elif id=="dispatch-unconditional":
        k="hooks:dispatch_hook";n=node(e[k]["source"]);a=[x for x in ast.walk(n) if isinstance(x,ast.For) and isinstance(x.target,ast.Name) and x.target.id=="hook"];assert len(a)==1
        a[0].body.append(ast.parse("hook_data = _hook_data").body[0]);e[k]["source"]=ast.unparse(n)
    elif id=="default-list":
        k="hooks:default_hooks";s=e[k]["source"];assert "event: [] for event in HOOKS" in s;e[k]["source"]=s.replace("event: [] for event in HOOKS","event: [None] for event in HOOKS")
    else:raise ValueError(id)
    I[id]=e
def match(a,e):
    u=e[a["unit"]];n=node(u["source"])
    if a["kind"]=="decl":return 0 if u["body"]==a["pattern"] else None
    if not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):return None
    if a["kind"]=="top":
        matches=[i for i,t in enumerate(body(n)) if norm(t)==a["pattern"]]
        return matches[0] if len(matches)==1 else None
    loops=[t for t in ast.walk(n) if isinstance(t,ast.For) and isinstance(t.target,ast.Name) and t.target.id==a["target"]]
    return 0 if len(loops)==1 and [norm(x) for x in loops[0].body]==a["pattern"] else None
positions={k:{a["id"]:match(a,e) for a in atoms} for k,e in I.items()}
def applies(ids,orders,e):
    p=positions[e];return all(p[i] is not None for i in ids) and all(all(p[x] is not None for x in o) and all(p[x]<p[y] for x,y in zip(o,o[1:])) for o in orders)
rows=H["rows"]+[{"id":c["id"],"epoch":m["id"],"truth":c["id"] not in m["false"]} for m in S["extra_controls"] for c in H["spec"]["claims"] if not c.get("unknown")]
for r in rows:
    v=applies(required[r["id"]],[order] if r["id"]=="dispatch" else [],r["epoch"]);r["reference_witness"]=v
    assert v==r["truth"],(r["id"],r["epoch"],v,r["truth"])
catalog="\n".join(a["id"]+" | "+a["unit"]+" | "+a["kind"]+" | "+(a["text"].replace("\n","\\n") if "text" in a else "for "+a["target"]+" body "+json.dumps(a["texts"])) for a in atoms)
authors=[]
for c in H["spec"]["claims"]:
    if c.get("unknown"):continue
    p="Claim: "+c["question"]+"\nSelect a complete set of source atoms sufficient for this exact conjunction. The verifier matches each selected atom in a future snapshot; top matches exact unique top-level statement, loop matches unique For target and complete body (iterator not checked), decl matches projected literal/import/class-base declaration. For required statement ordering, list one ordered sequence of top atom IDs from the same method. No dynamic runtime proof. Return only JSON {\"decision\":\"retain\",\"atoms\":[\"a1\"],\"orders\":[[\"a2\",\"a3\"]]} (all order atoms must also be listed in atoms), or {\"decision\":\"defer\",\"atoms\":[],\"orders\":[]}. Use minimum sufficient atoms, do not include unrelated source. Candidate atoms from initial source only:\n"+catalog
    authors.append({"id":c["id"],"prompt":p})
out={"atoms":atoms,"required":required,"order":order,"positions":positions,"rows":rows,"authors":authors,"extra_control_sources":{m["id"]:I[m["id"]] for m in S["extra_controls"]},"notes":S["notes"]}
(O/"witness-prepared.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({"atoms":len(atoms),"rows":len(rows),"truth":sum(r["truth"] for r in rows),"reference":sum(r["reference_witness"] for r in rows),"required":required,"order":order,"prompt_bytes":[len(t["prompt"].encode()) for t in authors]}))
