"""Source-bound fusion obligation: abstract optional values and a single deterministic callback.

Check exact upstream function bodies and actual edited client. Use symbolic callback
result and state transition, not arithmetic-only. The model does not cover exceptions
or infinite callback execution; those need separate reasoning.
"""
import pathlib,re,hashlib,json,subprocess,sys,time
root,out=map(pathlib.Path,sys.argv[1:]);module=(root/"baseline/src/gleam/option.gleam").read_text()
required=[
"pub fn map(over option: Option(a), with fun: fn(a) -> b) -> Option(b) {\n  case option {\n    Some(x) -> Some(fun(x))\n    None -> None\n  }\n}",
"pub fn flatten(option: Option(Option(a))) -> Option(a) {\n  case option {\n    Some(x) -> x\n    None -> None\n  }\n}",
"pub fn then(option: Option(a), apply fun: fn(a) -> Option(b)) -> Option(b) {\n  case option {\n    Some(x) -> fun(x)\n    None -> None\n  }\n}"]
assert all(module.count(x)==1 for x in required)
assert "option.flatten(option.map(o, f))" in (root/"baseline/src/probe.gleam").read_text()
assert "option.then(o, f)" in (root/"fused/src/probe.gleam").read_text()
assert "let _ = f(x) f(x)" in (root/"wrong/src/probe.gleam").read_text()
# Uninterpreted value/state domains permit arbitrary payloads and callback outcomes.
# State records abstract state before/after a terminating invocation, count is observable.
model="""(set-logic ALL)
(set-option :produce-models true)
(declare-sort A 0)
(declare-sort B 0)
(declare-sort S 0)
(declare-datatypes () ((OA noneA (someA (a A))) (OB noneB (someB (b B))) (OOB noneOuter (someOuter (inner OB)))))
(declare-fun result (A S) OB)
(declare-fun step (A S) S)
(declare-const o OA)
(declare-const state S)
(define-fun mapped () OOB (ite ((_ is someA) o) (someOuter (result (a o) state)) noneOuter))
(define-fun original () OB (ite ((_ is someOuter) mapped) (inner mapped) noneB))
(define-fun fused () OB (ite ((_ is someA) o) (result (a o) state) noneB))
(define-fun original_state () S (ite ((_ is someA) o) (step (a o) state) state))
(define-fun fused_state () S (ite ((_ is someA) o) (step (a o) state) state))
(define-fun original_calls () Int (ite ((_ is someA) o) 1 0))
(define-fun fused_calls () Int (ite ((_ is someA) o) 1 0))
(echo "fusion")
(push)
(assert (or (not (= original fused)) (not (= original_state fused_state)) (not (= original_calls fused_calls))))
(check-sat)
(pop)
(echo "duplicate_callback")
(push)
(assert (not (= original_calls (ite ((_ is someA) o) 2 0))))
(check-sat)
(get-value (original_calls))
(pop)
"""
(out/"fusion.smt2").write_text(model)
t=time.perf_counter_ns();p=subprocess.run(["z3","-smt2",str(out/"fusion.smt2")],capture_output=True,text=True,timeout=30);wall=(time.perf_counter_ns()-t)/1e6
(out/"solver.log").write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
assert [x for x in p.stdout.splitlines() if x in ("sat","unsat","unknown")]==["unsat","sat"],p.stdout
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
receipt={"frontier":dict(zip(["option.map","option.flatten","option.then"],map(sha,required))),"proof_scope":"symbolic optional values and arbitrary total deterministic callback state transition and result; single invocation count observable; excludes exceptions, divergence, allocation identity and full compiler semantics","solver":subprocess.check_output(["z3","--version"],text=True).strip(),"wall_ms":wall,"model_sha256":sha(model),"result":"unsat inequivalence","wrong":"sat duplicate callback"}
(out/"proof-receipt.json").write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
