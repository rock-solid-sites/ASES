"""Compare newly extracted closures with the separately retained prior run.

No edit names are used by the admission rule. Previous proof archive is
verified and linked to the exact original source; this is model input reuse,
not a portable whole-program proof certificate.
"""
import hashlib,json,pathlib,sys,time,zipfile,ast
base=pathlib.Path(__file__).resolve().parents[1]
out=pathlib.Path(sys.argv[1]);root=pathlib.Path(sys.argv[2])
def sha(b):return hashlib.sha256(b).hexdigest()
def checked(path,digest):
    b=path.read_bytes();assert sha(b)==digest;return zipfile.ZipFile(path)
# Use the identical previously committed derivation functions, without running
# the original experiment's top-level driver and assertions.
code=ast.parse((base/"extracted-frontier/compare.py").read_text())
selected=[n for n in code.body if isinstance(n,ast.FunctionDef) and n.name in ("sha","derive") or isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="roots" for t in n.targets)]
ns={"json":json,"hashlib":hashlib}
exec(compile(ast.Module(body=selected,type_ignores=[]),"<pinned-frontier-derivation>","exec"),ns)
derive=ns["derive"]
old_digest="90d034036da01c732e793d2fd1251eb682f5a5f4595b054eb78ef04b263d40ea"
proof_digest="49f369788aa4124607c15ca3f14a6e6a1c00ab93d8ecf99ad9402b9ff430f27f"
t=time.perf_counter_ns()
with checked(base/"extracted-frontier/evidence/qualified.zip",old_digest) as old, checked(base/"module-scale/evidence/verification.zip",proof_digest) as proof:
    prior=json.loads(old.read("comparison.json"))
    baseline=derive(json.loads(old.read("original.json")))
    assert baseline==prior["baseline"]
    inv=json.loads(old.read("source-inventories.json"))["original"]
    proof_inv=json.loads(proof.read("source-identities.json"))["inventories"]["baseline"]
    assert inv=={k.removeprefix("src/"):v for k,v in proof_inv.items() if k.startswith("src/")}
    receipt=json.loads(proof.read("proof-receipt.json"))
    assert sha(proof.read("fusion.smt2"))==receipt["model_sha256"]
    assert [s for s in proof.read("solver.log").decode().splitlines() if s in ("sat","unsat","unknown")]==["unsat","sat"]
    old_receipt={"native_key":baseline["native_key"],"compiled_key":baseline["compiled_key"],"source_inventory":inv,"proof_archive":proof_digest,"extraction_archive":old_digest,"model_sha256":receipt["model_sha256"],"claim":receipt["proof_scope"]}
acquire_ms=(time.perf_counter_ns()-t)/1e6
status={n:int(rc) for n,rc in (l.split() for l in (out/"compile-status.txt").read_text().splitlines())}
runtime={}
for l in (out/"runtime-status.txt").read_text().splitlines():
    n,target,rc=l.split();runtime.setdefault(n,{})[target]=int(rc)
inventories=json.loads((out/"source-inventories.json").read_text())
rows={}
for n in status:
    observed={str(p.relative_to(root/n/"src")):sha(p.read_bytes()) for p in (root/n/"src").rglob("*") if p.is_file()}
    assert observed==inventories[n],n
    assert status[n]==0,(n,(out/(n+"-emit.log")).read_text())
    t=time.perf_counter_ns();f=derive(json.loads((out/(n+".json")).read_text()))
    f["status"]="reusable_model_inputs" if f["closures_agree"] and f["native_key"]==old_receipt["native_key"] and f["compiled_key"]==old_receipt["compiled_key"] else "requires_new_proof"
    f["comparison_ms"]=(time.perf_counter_ns()-t)/1e6
    f["runtime"]=runtime[n]
    rows[n]=f
    assert runtime[n]=={"erlang":0,"javascript":0},n
assert rows["unrelated_client"]["status"]=="reusable_model_inputs"
assert rows["corrected_alias"]["closures_agree"]
assert rows["corrected_alias"]["compiled_key"]==baseline["compiled_key"]
assert rows["corrected_alias"]["native_key"]!=baseline["native_key"]
assert rows["function_value"]["status"]=="requires_new_proof"
# Report actual provider disagreement rather than force a direct-call interpretation.
report={"prior_receipt":old_receipt,"archive_validation_ms":acquire_ms,"snapshots":rows,"limits":"cross-run archived proof/model inputs and actual freshly extracted compiler/native closure comparison; no claim of portable target/environment certification or new equivalence for changed functions"}
(out/"followup.json").write_text(json.dumps(report,indent=2))
print(json.dumps({n:{"status":r["status"],"closure_agrees":r["closures_agree"],"native_only":r["native_only"],"compiled_only":r["compiled_only"],"runtime":r["runtime"],"same_compiled_key":r["compiled_key"]==baseline["compiled_key"]} for n,r in rows.items()},indent=2))
