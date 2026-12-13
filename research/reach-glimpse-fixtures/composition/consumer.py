"""Capability-aware consumer for exact, retained evidence; no implicit provider fusion."""
import hashlib,io,json,pathlib,zipfile
BASE=pathlib.Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(rel,digest):
    b=(BASE/rel).read_bytes()
    if sha(b)!=digest:raise ValueError("archive mismatch")
    return zipfile.ZipFile(io.BytesIO(b))
def load():
    with read("semantic-contract/evidence/reach-inventory-qualified.zip","9250fdf42d81c8147a44255b63f725ecb5841c09aeb8b8100c27bf3ed6163d90") as z:
        reach=json.loads(z.read("reach-contract.json")); comparison=json.loads(z.read("comparison.json"))
    with read("three-track/evidence/admission.zip","b826aac3c122f4b474005f3f3a0ed45a132c16e87734c285c616519d10d21ac3") as z:
        cg=json.loads(z.read("codegraph/codegraph-contract.json")); cgc=json.loads(z.read("codegraph/codegraph-comparison.json")); lineage=json.loads(z.read("codegraph/representation-lineage.json")); res=json.loads(z.read("resources/resource-contract.json")); proof=json.loads(z.read("transforms/verification-receipt.json"))
    return reach,comparison,cg,cgc,lineage,res,proof
def dispatch(task,e):
    reach,comp,cg,cgc,lineage,res,proof=e
    if task=="native_binding":
        return {"status":"observed","providers":["reach","gleam-lsp"],"counts":comp["counts"],"source":reach["source"]}
    if task=="generated_navigation":
        if lineage["origin_archive_sha256"]!="0916e005f42cbb494526c4f7046ae2c62495e16c978ff0b5df2202f447ed84f2":raise ValueError("lineage mismatch")
        return {"status":"observed","providers":["codegraph","reach"],"agreement":cgc["agreements"],"references":cgc["generated_references"],"source":cg["source"],"limitation":"function identities only"}
    if task=="observed_effect":
        return {"status":"observed_run_only","providers":["beam-trace"],"relationships":res["relationships"],"source":res["source"]}
    if task=="specialization":
        return {"status":"model_verified","providers":["source-model-bridge","z3","runtime-controls"],"receipt":proof}
    if task=="whole_package_types":
        return {"status":"requires_execution","providers":["official-gleam-compiler"],"glimpse_role":"import-closure type evidence only"}
    if task in ("runtime_points_to","static_independence","universal_equivalence"):
        return {"status":"not_established","providers":[]}
    raise ValueError("unknown task")
def qualify():
    e=load()
    tasks=("native_binding","generated_navigation","observed_effect","specialization","whole_package_types","runtime_points_to","static_independence","universal_equivalence")
    rows={t:dispatch(t,e) for t in tasks}
    assert rows["native_binding"]["counts"]=={"binding_agrees":31,"explicit_unknown":8}
    assert len(rows["generated_navigation"]["agreement"])==7
    assert len(rows["observed_effect"]["relationships"])==3
    assert rows["specialization"]["receipt"]["reuse_controls"]["changed_arithmetic_invalidates"]
    assert rows["whole_package_types"]["providers"]==["official-gleam-compiler"]
    assert all(rows[t]["status"]=="not_established" for t in tasks[-3:])
    return rows
if __name__=="__main__":print(json.dumps(qualify(),indent=2))
