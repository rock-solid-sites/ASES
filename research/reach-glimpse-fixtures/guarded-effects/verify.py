"""Verify extracted operation plans using symbolic state transitions and independent runtime receipts."""
import pathlib,json,itertools,sys,subprocess,hashlib
out=pathlib.Path(sys.argv[1]);plans=json.loads((out/"plans.json").read_text());inv=json.loads((out/"inventory.json").read_text())
assert all(hashlib.sha256((out/f).read_bytes()).hexdigest()==h for f,h in inv.items())
# Explicit trusted bridge: verify exact operation implementations in each FFI.
# This is a manually specified narrow semantics, not arbitrary FFI inference.
erl=(out/"effects_ffi.erl").read_text();js=(out/"effects_ffi.mjs").read_text()
for s in ("put_a(X) -> erlang:put(a,X), X.","put_b(X) -> erlang:put(b,X), X.","take_a() -> V=erlang:get(a), erlang:put(a,-1), V.","take_b() -> V=erlang:get(b), erlang:put(b,-1), V.","fail_b() -> erlang:error(probe_failure)."):assert erl.count(s)==1
for s in ("function put_a(x){a=x;return x;}","function put_b(x){b=x;return x;}","function take_a(){const v=a;a=-1;return v;}","function take_b(){const v=b;b=-1;return v;}","function fail_b(){throw new Error(\"probe_failure\");}"):assert js.count(s)==1
index={(p["name"],p["b"],p["c"],p["reverse"]):p for p in plans}
assert len(index)==40
def simulate(p,a,b,x,include_unknown=False):
    state={"a":a,"b":b};vals={}
    for e in p["events"]:
        op=e["op"]
        if op=="fail_b":return ("fail",0,0,state["a"],state["b"])
        if op=="mystery":
            if not include_unknown:raise ValueError("opaque")
            # Independent runtime-oracle semantics, intentionally NOT admitted
            # by the symbolic bridge.
            resource="a";v=state[resource];state[resource]=-1
        else:
            mode,resource=op.split("_")
            if mode=="put":assert e["args"]==["x"];state[resource]=x;v=x
            else:assert mode=="take" and not e["args"];v=state[resource];state[resource]=-1
        vals[e["id"]]=v
    return ("ok",*(vals[i] for i in p["result"]),state["a"],state["b"])
def symbolic(p):
    # Expressions over unbounded mathematical integers; no arithmetic beyond
    # assignment and sentinel. Failure halts subsequent planned operations.
    state={"a":"a","b":"b"};vals={}
    for e in p["events"]:
        op=e["op"]
        if op=="mystery":return None
        if op=="fail_b":return ("1","0","0",state["a"],state["b"])
        mode,r=op.split("_")
        if mode=="put":assert e["args"]==["x"];state[r]="x";v="x"
        else:assert mode=="take" and not e["args"];v=state[r];state[r]="(- 1)"
        vals[e["id"]]=v
    return ("0",*(vals[i] for i in p["result"]),state["a"],state["b"])
def read_runtime(target):
    rows={}
    for line in (out/(target+".log")).read_text().splitlines():
        if not line.startswith("OBS "):continue
        _,n,b,c,r,a,z,x,k,p,q,sa,sb=line.split()
        key=(n,b=="true",c=="true",r=="true",int(a),int(z),int(x))
        assert key not in rows;rows[key]=(k,int(p),int(q),int(sa),int(sb))
    return rows
runtime={t:read_runtime(t) for t in ("erlang","javascript")}
assert runtime["erlang"]==runtime["javascript"]
expected={}
for n,b,c,r,a,z,x in itertools.product(("correlated","independent","same","partial","unknown"),(True,False),(True,False),(True,False),(-1,0,2),(-1,0,2),(-1,0,2)):
    expected[n,b,c,r,a,z,x]=simulate(index[n,b,c,r],a,z,x,True)
assert runtime["erlang"]==expected
# Check each guard pair independently, with an independently enumerated runtime
# negative witness where the unbounded solver finds a difference.
rows=[];scripts=[]
for n,b,c in itertools.product(("correlated","independent","same","partial","unknown"),(True,False),(True,False)):
    p,q=index[n,b,c,False],index[n,b,c,True]
    # Confirm labels in result are stable despite execution reversal.
    assert len(p["events"])==len(q["events"])==2
    assert [e["op"] for e in p["events"]]==list(reversed([e["op"] for e in q["events"]]))
    a,z=symbolic(p),symbolic(q)
    witnesses=[list(v) for v in itertools.product((-1,0,2),repeat=3) if expected[n,b,c,False,*v]!=expected[n,b,c,True,*v]]
    if a is None or z is None:status="unknown"
    else:
        smt="(set-logic QF_LIA)\n(declare-const a Int)\n(declare-const b Int)\n(declare-const x Int)\n(assert (or "+" ".join(f"(not (= {i} {j}))" for i,j in zip(a,z))+"))\n(check-sat)\n"
        proc=subprocess.run(["z3","-in"],input=smt,text=True,capture_output=True,timeout=15)
        assert proc.returncode==0 and proc.stdout.strip() in ("sat","unsat"),proc
        status=proc.stdout.strip();assert (status=="sat")==bool(witnesses)
        scripts.append({"name":n,"b":b,"c":c,"smt":smt,"result":status})
    rows.append({"name":n,"b":b,"c":c,"plan_ab":p["events"],"plan_ba":q["events"],"result":status,"runtime_witness_count":len(witnesses),"witness":witnesses[0] if witnesses else None})
summary={n:{s:sum(r["name"]==n and r["result"]==s for r in rows) for s in ("unsat","sat","unknown")} for n in ("correlated","independent","same","partial","unknown")}
assert summary=={"correlated":{"unsat":4,"sat":0,"unknown":0},"independent":{"unsat":2,"sat":2,"unknown":0},"same":{"unsat":0,"sat":4,"unknown":0},"partial":{"unsat":0,"sat":4,"unknown":0},"unknown":{"unsat":0,"sat":0,"unknown":4}}
report={"summary":summary,"runtime_observations_per_target":len(expected),"guard_obligations":len(rows),"rows":rows,"solver":subprocess.check_output(["z3","--version"],text=True).strip(),"scope":"guarded two-operation sequential commutativity, labelled outputs, final two-cell state and failure outcome; no concurrent scheduling, timing, trace order, allocation, exceptions beyond explicit probe failure, arbitrary FFI or JS unbounded integer claim"}
(out/"report.json").write_text(json.dumps(report,indent=2));(out/"obligations.json").write_text(json.dumps(scripts,indent=2));print(json.dumps({k:report[k] for k in ("summary","runtime_observations_per_target","guard_obligations","scope")},indent=2))
