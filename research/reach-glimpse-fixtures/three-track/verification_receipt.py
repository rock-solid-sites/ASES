"""Validate retained model result and demonstrate scoped invalidation, not universal proof reuse."""
import copy,hashlib,json,pathlib,re,sys,zipfile
BASE=pathlib.Path(__file__).resolve().parent.parent
ORIGIN="55f789bf944f40c9d258f15bc809c6fc4e51b229dd983e300cb4649dee70a0c5"
RESULT="701387e21f7ce81a9dff8e6aa57fb956e08f5887e8f9b18007c760a6882bf482"
def sha(b):return hashlib.sha256(b).hexdigest()
def checked(p,d):
    assert sha(p.read_bytes())==d
    return zipfile.ZipFile(p)
def unique_line(text,pattern):
    found=re.findall(pattern,text,re.M)
    assert len(found)==1,pattern
    return found[0]
def frontier(src):
    fixture=src["src/fixture.gleam"].decode()
    left=src["src/left.gleam"].decode()
    # Scope includes exact function bodies and binding, not just graph topology.
    slices={
      "import":unique_line(fixture,r"^import left as l$"),
      "original":unique_line(fixture,r"^pub fn original\(x: Int\) -> Int \{ indirect\(l\.value, x\) \}$"),
      "indirect":unique_line(fixture,r"^pub fn indirect\(f: fn\(Int\) -> Int, x: Int\) -> Int \{ f\(x\) \}$"),
      "left.value":unique_line(left,r"^pub fn value\(x: Int\) -> Int \{ x \+ \d+ \}$")
    }
    return {k:sha(v.encode()) for k,v in slices.items()}
def main(out):
    with checked(BASE/"evidence/reach-compiler.zip",ORIGIN) as z, checked(BASE/"three-track/evidence/transforms.zip",RESULT) as r:
        files={n.removeprefix("source/"):z.read(n) for n in z.namelist() if n.startswith("source/") and not n.endswith("/")}
        receipt=json.loads(r.read("source-identities.json"))
        assert receipt["archive_sha256"]==ORIGIN
        baseline=receipt["inventories"]["baseline"]
        assert all(baseline[k]==sha(v) for k,v in files.items())
        model=r.read("obligations.smt2").decode()
        log=r.read("solver.log").decode()
        assert [l for l in log.splitlines() if l in ("sat","unsat","unknown")]==["unsat","sat"]
        assert "((x 0))" in log
        old=files["src/fixture.gleam"]
        left=files["src/left.gleam"].decode()
        constant=int(re.fullmatch(r"pub fn value\(x: Int\) -> Int \{ x \+ (\d+) \}\s*",left).group(1))
        assert constant==10
        needle=b"pub fn original(x: Int) -> Int { indirect(l.value, x) }"
        for name,k in (("changed",constant),("wrong",constant+1)):
            body=old.replace(needle,f"pub fn original(x: Int) -> Int {{ x + {k} }}".encode())
            assert receipt["inventories"][name]["src/fixture.gleam"]==sha(body)
            assert all(baseline[f]==h for f,h in receipt["inventories"][name].items() if f!="src/fixture.gleam")
        assert "(define-fun left_value ((v Int)) Int (+ v 10))" in model
        assert "(define-fun transformed ((v Int)) Int (+ v 10))" in model
        assert "(define-fun wrong ((v Int)) Int (+ v 11))" in model
        statuses={tuple(l.split()[:2]):int(l.split()[2]) for l in r.read("runtime-status.txt").decode().splitlines()}
        assert statuses=={(v,t):int(v=="wrong") for v in ("baseline","changed","wrong") for t in ("erlang","javascript")}
        assert b"-89" in r.read("wrong-erlang.log") and b"-89" in r.read("wrong-javascript.log")
        fp=frontier(files)
        arithmetic=copy.deepcopy(files);arithmetic["src/left.gleam"]=arithmetic["src/left.gleam"].replace(b"x + 10",b"x + 11")
        assert frontier(arithmetic)!=fp
        changed_binding=copy.deepcopy(files);changed_binding["src/fixture.gleam"]=old.replace(b"import left as l",b"import right as l")
        try:frontier(changed_binding)
        except AssertionError:pass
        else:raise AssertionError("changed binding admitted")
        unrelated=copy.deepcopy(files);unrelated["src/orphan.gleam"]=unrelated["src/orphan.gleam"].replace(b"x + 100",b"x + 101")
        assert unrelated!=files and frontier(unrelated)==fp
        # Unrelated edit preserves these *model inputs*, not entire package validity.
        result={"origin_archive_sha256":ORIGIN,"evidence_archive_sha256":RESULT,"frontier_hashes":fp,"model_sha256":sha(model.encode()),"solver":r.read("z3-version.txt").decode().strip(),"proof_scope":"unbounded mathematical integer result of this exact pure direct forwarding pattern; no external effects; no compiler-correctness or JS numeric proof","proof_result":"no counterexample in model","negative_control":"x=0","runtime_status":[{"variant":v,"target":t,"exit":status} for (v,t),status in statuses.items()],"reuse_controls":{"changed_arithmetic_invalidates":True,"changed_binding_rejected":True,"unrelated_edit_preserves_model_inputs":True},"reuse_boundary":"Full source/runtime receipts are not reusable merely because the restricted model fingerprint matches. Recheck environment, imports, compilation, effects, and observation scope when changed."}
        out.mkdir(parents=True,exist_ok=True)
        (out/"verification-receipt.json").write_text(json.dumps(result,indent=2))
        print(json.dumps(result["reuse_controls"]))
if __name__=="__main__":main(pathlib.Path(sys.argv[1]))
