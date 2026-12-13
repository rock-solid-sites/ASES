"""Derive frontiers from actual extracted graphs; compare with previous proof scope.

No edit-name-based admission. The old model is only admitted for unchanged
semantic declaration/compiled-body fingerprints; changed ones require new proof.
"""
import hashlib,json,pathlib,sys,time
out=pathlib.Path(sys.argv[1])
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()
roots={"probe:baseline/2","probe:fused/2"}
def derive(d):
    native=d["native"]; compiled=d["compiled"]
    nf={f["id"]:f for m in native["modules"].values() for f in m["functions"]}
    cf={f["id"]:f for m in compiled.values() for f in m["functions"]}
    assert roots<=nf.keys() and roots<=cf.keys()
    def walk(graph,defs):
        seen=set();pending=list(roots);outside=set()
        while pending:
            x=pending.pop()
            if x in seen:continue
            seen.add(x)
            for t in graph.get(x,[]):
                if t in defs:pending.append(t)
                else:outside.add(t)
        return seen,outside
    ng={}
    for a,b in native["edges"]:ng.setdefault(a,[]).append(b)
    cg={x:[t for k,t in f["calls"] if k in ("named","reference")] for x,f in cf.items()}
    ns,ne=walk(ng,nf);cs,ce=walk(cg,cf)
    # All declarations in native closure's modules have conservative type/import/
    # constant context hashes. No whole module or edit-family allowlist.
    nm={x.rsplit(":",1)[0] for x in ns};cm={x.rsplit(":",1)[0] for x in cs}
    native_fp={"functions":{x:nf[x]["hash"] for x in sorted(ns)},"contexts":{m:native["modules"][m]["context"] for m in sorted(nm)},"external":sorted(ne)}
    compiled_fp={"functions":{x:cf[x]["hash"] for x in sorted(cs)},"contexts":{m:compiled[m]["context"] for m in sorted(cm)},"external":sorted(ce),"dynamic":{x:[t for k,t in cf[x]["calls"] if k=="dynamic"] for x in sorted(cs)}}
    return {"native":native_fp,"compiled":compiled_fp,"native_key":sha(native_fp),"compiled_key":sha(compiled_fp),"native_only":sorted(ns-cs),"compiled_only":sorted(cs-ns),"closures_agree":ns==cs}
status={n:int(rc) for n,rc in (l.split() for l in (out/"compile-status.txt").read_text().splitlines())}
runtime={}
for l in (out/"runtime-status.txt").read_text().splitlines():
    n,t,rc=l.split();runtime.setdefault(n,{})[t]=int(rc)
raw={n:json.loads((out/(n+".json")).read_text()) for n,rc in status.items() if rc==0}
base=derive(raw["original"])
assert base["closures_agree"] and not base["native"]["external"] and not base["compiled"]["external"]
rows={}
for n in status:
    t=time.perf_counter_ns()
    if status[n]:r={"status":"compile_rejected","native_key":None,"compiled_key":None}
    else:
        r=derive(raw[n])
        # Both views are required to retain the scoped model evidence; target
        # changes remain separate even when Erlang lowering is unchanged.
        r["status"]="reusable_model_inputs" if r["closures_agree"] and r["native_key"]==base["native_key"] and r["compiled_key"]==base["compiled_key"] else "requires_new_proof"
    r["runtime"]=runtime[n];r["comparison_ms"]=(time.perf_counter_ns()-t)/1e6;rows[n]=r
# Predictions are independent assertions, NOT inputs to the decision.
for n in ("original","new_comment","new_unrelated_function","unrelated_recursive","ffi_target_change","restore"):
    assert rows[n]["status"]=="reusable_model_inputs",(n,rows[n]["status"])
for n in ("binding_alias","target_attribute","type_declaration","partial_callback","transitive_helper","helper_body_change"):
    assert rows[n]["status"]!="reusable_model_inputs",(n,rows[n]["status"])
assert rows["new_invalid_module"]["status"]=="compile_rejected"
for n in ("transitive_helper","helper_body_change"):
    assert "gleam/option:invoke_extra/2" in rows[n]["compiled"]["functions"]
assert rows["transitive_helper"]["compiled_key"]!=rows["helper_body_change"]["compiled_key"]
assert rows["ffi_target_change"]["runtime"]=={"erlang":0,"javascript":1}
assert rows["target_attribute"]["runtime"]["javascript"]!=0
report={"baseline":base,"snapshots":rows,"scope":"Erlang compiler emitted AST plus Reach native dependency closure; model inputs unchanged only, no new proof for changed computation; native context hashes include all types, imports, constants of reached modules; function references only compiler view; runtime separate","limits":["no arbitrary sound points-to or effect analysis","Glance and Reach share parser; compiler output independent for selected named relationships","native normalized spans excluded, generated annotations excluded, docs excluded","target-specific whole package controls not proof of JS lowering"]}
(out/"comparison.json").write_text(json.dumps(report,indent=2));print(json.dumps({n:{"status":r["status"],"runtime":r["runtime"],"closure_agrees":r.get("closures_agree")} for n,r in rows.items()},indent=2))
