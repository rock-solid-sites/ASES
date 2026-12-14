"""Independent guarded proof replay and concurrency discriminator.

Read exact prior evidence. The new symbolic formula uses independently stated
resource selectors and state-transition equations, not the prior AST translator.
Unknown external effects have no positive proof. Concurrency model is synthetic.
"""
import pathlib,sys,zipfile,hashlib,json,itertools,subprocess
base=pathlib.Path(__file__).resolve().parents[1];out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
p=base/"guarded-effects/evidence/qualified.zip"
assert hashlib.sha256(p.read_bytes()).hexdigest()=="8ccff0c397ed3e7789194728e83be89a9631dbe434eb42cc50c548f1d3110fe6"
with zipfile.ZipFile(p) as z:
    report=json.loads(z.read("report.json"));prior=json.loads(z.read("obligations.json"));plans=json.loads(z.read("plans.json"))
    assert len(plans)==40 and len(prior)==16
    inv=json.loads(z.read("inventory.json"))
    assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in inv.items())
def solve(s,engine):
    cmd=["z3","-in"] if engine=="z3" else ["cvc5","--lang=smt2"]
    p=subprocess.run(cmd,input=s,text=True,capture_output=True,timeout=20)
    assert p.returncode==0 and p.stdout.strip() in ("sat","unsat"),(cmd,p.stdout,p.stderr)
    return p.stdout.strip()
replays=[]
for q in prior:
    results={s:solve(q["smt"],s) for s in ("z3","cvc5")}
    assert set(results.values())=={q["result"]}
    replays.append({"name":q["name"],"b":q["b"],"c":q["c"],"results":results})
# Symbolic selectors. w=true means A, r=true means A; r=false means B.
# The read returns its prior value then resets that cell. Compare both labelled
# outputs and final states; the writer returns x in both orders.
prefix="""(set-logic QF_LIA)
(declare-const b Bool)
(declare-const c Bool)
(declare-const a Int)
(declare-const z Int)
(declare-const x Int)
"""
def script(w,r,claim):
    return prefix+f"""
(define-fun w () Bool {w})
(define-fun r () Bool {r})
(define-fun wa () Int (ite w x a))
(define-fun wz () Int (ite w z x))
(define-fun ab_read () Int (ite r wa wz))
(define-fun ab_a () Int (ite r (- 1) wa))
(define-fun ab_z () Int (ite r wz (- 1)))
(define-fun ba_read () Int (ite r a z))
(define-fun ra () Int (ite r (- 1) a))
(define-fun rz () Int (ite r z (- 1)))
(define-fun ba_a () Int (ite w x ra))
(define-fun ba_z () Int (ite w rz x))
(define-fun diff () Bool (or (not (= ab_read ba_read)) (not (= ab_a ba_a)) (not (= ab_z ba_z))))
(assert {claim})
(check-sat)
"""
cases={
"correlated_universal":("b","(not b)","diff","unsat"),
"independent_when_equal":("b","(not c)","(and (= b c) diff)","unsat"),
"independent_when_unequal_counterexample":("b","(not c)","(and (not (= b c)) diff)","sat"),
"same_resource_counterexample":("b","b","diff","sat"),
"distinct_guard_necessary_and_sufficient_for_all_states":("b","(not c)","(xor diff (and (= w r) (or (not (= x (- 1))) (not (= (ite r a z) x)))))","unsat"),
}
symbolic=[]
for n,(w,r,claim,expected) in cases.items():
    s=script(w,r,claim);results={e:solve(s,e) for e in ("z3","cvc5")};assert set(results.values())=={expected},(n,results)
    symbolic.append({"name":n,"smt":s,"results":results})
# Concurrency discriminator: two destructive reads of the same cell.
# In the restricted observation (labelled outputs/final cell) the sequential
# orders agree when the initial cell is -1, but even where both serial orders
# are allowed, an interleaving can yield neither serial result. Distinct cells
# are checked with every order-preserving interleaving.
schedules=[s for s in itertools.permutations(("L.read","L.reset","R.read","R.reset")) if s.index("L.read")<s.index("L.reset") and s.index("R.read")<s.index("R.reset")]
def run(schedule,initial,resources):
    cells=list(initial);reads={}
    for event in schedule:
        label,op=event.split(".");r=resources[label]
        if op=="read":reads[label]=cells[r]
        else:cells[r]=-1
    return (reads["L"],reads["R"],tuple(cells))
checks=0;nonserial=[];distinct=0
for vals in itertools.product((-1,0,2),repeat=2):
    for same in (False,True):
        rs={"L":0,"R":0 if same else 1}
        serial={run(s,vals,rs) for s in (("L.read","L.reset","R.read","R.reset"),("R.read","R.reset","L.read","L.reset"))}
        for s in schedules:
            result=run(s,vals,rs);checks+=1
            if not same:
                assert len(serial)==1 and result in serial
                distinct+=1
            elif result not in serial:nonserial.append({"state":vals,"schedule":s,"result":result,"serial_outcomes":sorted(serial)})
assert nonserial and distinct==54
# Stronger discriminator: two increments implemented as read/write.
# Sequential operations commute for all states when no return value is observed,
# but interleaving may lose an update. This directly refutes an inference from
# serial commutation to unrestricted concurrency.
incs=[]
for s in schedules:
    cell=0;local={}
    for event in s:
        label,op=event.split(".")
        if op=="read":local[label]=cell
        else:cell=local[label]+1
    incs.append({"schedule":s,"final":cell})
assert sum(x["final"]==1 for x in incs)==4
result={"prior_obligations_replayed":len(replays),"solver_results":replays,"symbolic_guard_results":symbolic,"concurrency":{"read_reset_interleavings":checks,"distinct_resource_checks":distinct,"same_resource_nonserial_outcomes":len(nonserial),"example":nonserial[0],"increment_interleavings":incs},"scope":"independent symbolic two-cell model, exact previous artifact replay; concurrency examples synthetic microsteps, not actual asynchronous FFI runtime or proof of arbitrary scheduling","solver_versions":{s:subprocess.check_output([s,"--version"],text=True).splitlines()[0] for s in ("z3","cvc5")}}
(out/"replay.json").write_text(json.dumps(result,indent=2));print(json.dumps({"replayed":len(replays),"symbolic":{x["name"]:x["results"] for x in symbolic},"concurrency":result["concurrency"],"solver_versions":result["solver_versions"]},indent=2))
