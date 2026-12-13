"""Compare normalized identities, keep compiler and native evidence separate."""
import pathlib,json,hashlib,sys,time,zipfile
out=pathlib.Path(sys.argv[1]);base=pathlib.Path(__file__).resolve().parents[1]
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()
roots={"probe:baseline/2","probe:fused/2"}
def derive(d):
    n,c=d["native"],d["compiled"]
    nf={f["id"]:f for m in n["modules"].values() for f in m["functions"]}
    cf={f["id"]:f for m in c.values() for f in m["functions"]}
    cg={k:[t for kind,t in v["calls"] if kind in ("named","reference")] for k,v in cf.items()}
    ng={}
    for a,b in n["reach_edges"]:ng.setdefault(a,[]).append(b)
    # A candidate is not a call edge unless independently corroborated by the
    # normalized compiler AST named invocation. Preserve candidate provenance.
    admitted=[]
    for a,b in n["flow_candidates"]:
        if ["named",b] in cf.get(a,{}).get("calls",[]):
            ng.setdefault(a,[]).append(b);admitted.append([a,b])
    def walk(g,defs):
        seen=set();pending=list(roots);ext=set()
        while pending:
            a=pending.pop()
            if a in seen:continue
            seen.add(a)
            for b in g.get(a,[]):
                if b in defs:pending.append(b)
                else:ext.add(b)
        return seen,ext
    ns,ne=walk(ng,nf);cs,ce=walk(cg,cf)
    nfp={"functions":{k:nf[k]["hash"] for k in sorted(ns)},"contexts":{k:n["modules"][k]["context"] for k in sorted({s.rsplit(":",1)[0] for s in ns})},"external":sorted(ne)}
    cfp={"functions":{k:cf[k]["hash"] for k in sorted(cs)},"contexts":{k:c[k]["context"] for k in sorted({s.rsplit(":",1)[0] for s in cs})},"external":sorted(ce),"dynamic":{k:[t for kind,t in cf[k]["calls"] if kind=="dynamic"] for k in sorted(cs)}}
    return {"native_key":sha(nfp),"compiled_key":sha(cfp),"native":nfp,"compiled":cfp,"agrees":ns==cs,"native_only":sorted(ns-cs),"compiled_only":sorted(cs-ns),"flow_candidates":n["flow_candidates"],"corroborated_flow":admitted}
status={n:int(rc) for n,rc in (l.split() for l in (out/"compile-status.txt").read_text().splitlines())}
runtime={}
for l in (out/"runtime-status.txt").read_text().splitlines():
    n,t,rc=l.split();runtime.setdefault(n,{})[t]=int(rc)
raw={n:json.loads((out/(n+".json")).read_text()) for n,rc in status.items() if rc==0}
baseline=derive(raw["original"])
assert baseline["agrees"] and not baseline["native"]["external"] and not baseline["compiled"]["external"]
# Link the newly normalized baseline to the exact original proof source.
p=base/"module-scale/evidence/verification.zip"
assert hashlib.sha256(p.read_bytes()).hexdigest()=="49f369788aa4124607c15ca3f14a6e6a1c00ab93d8ecf99ad9402b9ff430f27f"
with zipfile.ZipFile(p) as z:
    orig=json.loads(z.read("source-identities.json"))["inventories"]["baseline"]
    inv=json.loads((out/"inventories.json").read_text())["original"]
    assert inv=={k.removeprefix("src/"):v for k,v in orig.items() if k.startswith("src/")}
    assert [s for s in z.read("solver.log").decode().splitlines() if s in ("sat","unsat","unknown")]==["unsat","sat"]
rows={}
for n,rc in status.items():
    if rc:r={"status":"compile_rejected"}
    else:
        r=derive(raw[n])
        r["status"]="normalized_match" if r["agrees"] and r["native_key"]==baseline["native_key"] and r["compiled_key"]==baseline["compiled_key"] else "withheld"
        r["same_native"]=r["native_key"]==baseline["native_key"];r["same_compiled"]=r["compiled_key"]==baseline["compiled_key"]
    r["runtime"]=runtime[n];rows[n]=r
# Do not silently convert conservative abstentions on positive cases into successes.
assert all(rows[n]["status"]!="normalized_match" for n in ("shadow","duplicate","helper_change","partial","target","retarget"))
assert rows["unused_client"]["status"]=="normalized_match"
assert all(rows[n]["runtime"]=={"erlang":0,"javascript":0} for n in ("original","alias","type_alpha","function_value","copy_chain","unused_client"))
assert all(rows[n]["runtime"]["erlang"]!=0 for n in ("shadow","duplicate","helper_change","partial","retarget"))
assert rows["target"]["runtime"]["javascript"]!=0
report={"baseline":baseline,"snapshots":rows,"scope":"narrow alias/type alpha normalization and linear local callable-value chains; two views and exact prior source receipt; not arbitrary source equivalence or portable proof admission","limits":["normalization restricted to two probe roots; types declared in reached module contexts; compiler check and separate runtime controls","flow candidates not universal points-to; unknown/shadow/duplicate effects withhold","does not prove compiler correctness, JS lowering, termination or failure equivalence"]}
(out/"comparison.json").write_text(json.dumps(report,indent=2))
print(json.dumps({n:{k:r.get(k) for k in ("status","same_native","same_compiled","agrees","flow_candidates","corroborated_flow","runtime")} for n,r in rows.items()},indent=2))
