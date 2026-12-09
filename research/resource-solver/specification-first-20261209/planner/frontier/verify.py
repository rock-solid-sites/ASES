"""Bounded exact and heuristic frontier comparison, with independently labelled counterexamples."""
import copy
import json
import random
import sys
import time
from frontier import (preflight,closure,dimensions,actual_metrics,independent_errors,
                      exact,frontier,search,dominates,records,canonical)

def snapshot(h=6):
    return dict(horizon=h,accounts={},environments={"local":dict(cpu=2,ram=4,slots=1,account=None)},
                policy={"p":[]},tasks=[])

def task(t,duration=1,deadline=6,value=1,modes=("local",),deps=(),**kw):
    return dict(id=t,project="p",duration=duration,deadline=deadline,value=value,
                modes=list(modes),deps=list(deps),cpu=1,ram=1,**kw)

def req(d,required=(),frozen=None,hard=None):
    return dict(snapshot=d,required=list(required),frozen=frozen or {},hard=hard or {})

def cloud(d,a,e,credits=3,reserve=1,period=3):
    d["accounts"][a]=dict(credits=credits,reserve=reserve,period=period)
    d["environments"][e]=dict(cpu=2,ram=4,slots=1,account=a)
    if a not in d["policy"]["p"]:d["policy"]["p"].append(a)

def pos(env,start):return dict(env=env,start=start)

def labelled():
    d=snapshot(4)
    d["tasks"]=[task("bonus",2,2,100),task("prep",1,3,1),task("finish",2,4,1,deps=["prep"])]
    yield "required-closure",req(d,["finish"],hard={"finish":4})

    d=snapshot(5)
    cloud(d,"a","cloud-a",period=2);cloud(d,"b","cloud-b",period=2)
    d["tasks"]=[task("build",3,5,1,("local","cloud-a","cloud-b"),mode_overrides={
        "cloud-a":{"duration":1,"credits":1},"cloud-b":{"duration":1,"credits":1}}),
        task("check",1,5,2,deps=["build"])]
    # Retain the original local-dominance case. In the neighbor, later-period
    # cloud completion is earlier than local, so period identity changes the frontier.
    yield "distinct-allowances",req(d,["build"])
    later=copy.deepcopy(d);later["tasks"][0]["duration"]=4
    yield "distinct-period-neighbor",req(later,["build"])

    d=snapshot(6);cloud(d,"a","cloud-a",period=3)
    d["environments"]["cloud-a2"]=dict(cpu=2,ram=4,slots=1,account="a")
    d["tasks"]=[task("fixed",1,6,1,("cloud-a",)),task("peer",1,6,1,("cloud-a2",)),
                task("extra",1,6,3,("cloud-a2",))]
    yield "frozen-budget",req(d,["peer"],{"fixed":pos("cloud-a",1)},{"peer":2,"extra":2})

    d=snapshot(6);d["tasks"]=[task("impossible",7)]
    yield "impossible-required",req(d,["impossible"])

    d=snapshot(4);d["tasks"]=[task("a",2,4),task("z",2,4)]
    yield "narrow-trap",req(d,["a"],{"z":pos("local",0)},{"a":4})

    d=snapshot(4);d["tasks"]=[task("a",1,4,modes=("local","local")),task("b",1,4)]
    yield "equal-vector",req(d,["a","b"])

def generated(seed,count):
    rng=random.Random(seed);d=snapshot(6)
    cloud(d,"a","cloud-a",credits=4,reserve=1,period=3)
    cloud(d,"b","cloud-b",credits=3,reserve=1,period=3)
    for i in range(count):
        deps=[f"t{j}" for j in range(i) if rng.random()<.28]
        modes=["local","cloud-a"] if i%2==0 else ["local","cloud-b"]
        if i==count-1:modes.append("cloud-b" if i%2==0 else "cloud-a")
        duration=rng.randint(1,3)
        t=task(f"t{i}",duration,rng.randint(2,6),rng.randint(1,5),modes,deps,
               mode_overrides={e:{"duration":max(1,duration-1),"credits":rng.randint(1,2)} for e in modes if e!="local"})
        d["tasks"].append(t)
    required=[f"t{count-1}"]
    frozen={"t0":pos("local",0)} if seed%2==0 else {}
    hard={f"t{count-1}":5} if seed%3==0 else {}
    return req(d,required,frozen,hard)

def targeted(mutant=None):
    cases=dict(labelled())
    r=cases["required-closure"]
    assert closure(r,mutant)=={"prep","finish"},("BEHAVIOR",mutant,"prerequisite closure")
    assert independent_errors(r,{},mutant),("BEHAVIOR",mutant,"mandatory missing")
    good={"prep":pos("local",0),"finish":pos("local",1)}
    assert not independent_errors(r,good,mutant)
    r=cases["frozen-budget"]
    good={"fixed":pos("cloud-a",1),"peer":pos("cloud-a2",0)}
    assert not independent_errors(r,good,mutant)
    bad={**good,"fixed":pos("cloud-a",0)}
    assert independent_errors(r,bad,mutant),("BEHAVIOR",mutant,"frozen mismatch")
    bad={**good,"peer":pos("cloud-a2",2)}
    assert independent_errors(r,bad,mutant),("BEHAVIOR",mutant,"hard deadline")
    bad={**good,"extra":pos("cloud-a2",1)}
    assert independent_errors(r,bad,mutant),("BEHAVIOR",mutant,"protected shared budget")
    r=cases["distinct-allowances"]
    plans=[{"build":pos("cloud-a",0),"check":pos("local",1)},
           {"build":pos("cloud-b",0),"check":pos("local",1)},
           {"build":pos("cloud-a",2),"check":pos("local",3)}]
    assert len(frontier(r,plans,mutant))==3,("BEHAVIOR",mutant,"independent account-period dimensions")
    print("TARGETED PASS",flush=True)
    if mutant:return
    # Invalid preflight, never report an invalid problem as infeasible.
    for name,mutate in [
        ("required",lambda x:x["required"].append("missing")),
        ("frozen-mode",lambda x:x["frozen"].update(fixed=pos("unknown",1))),
        ("frozen-start",lambda x:x["frozen"].update(fixed=pos("cloud-a",-1))),
        ("deadline",lambda x:x["hard"].update(peer=0)),
        ("cycle",lambda x:x["snapshot"]["tasks"][0]["deps"].append("peer") or x["snapshot"]["tasks"][1]["deps"].append("fixed"))]:
        r=copy.deepcopy(cases["frozen-budget"]);mutate(r)
        try:preflight(r)
        except ValueError:pass
        else:raise AssertionError(("invalid input accepted",name))

def timed(fn,*args):
    w=time.perf_counter_ns();c=time.process_time_ns()
    out=fn(*args)
    return out,(time.perf_counter_ns()-w)/1e6,(time.process_time_ns()-c)/1e6

def replay(name,r):
    before=copy.deepcopy(r)
    (ref,total,feasible,unique),wall,cpu=timed(exact,r)
    print("EXACT",json.dumps(dict(name=name,dimensions=dimensions(r["snapshot"]),mandatory=sorted(closure(r)),
        enumerated=total,feasible=feasible,unique_vectors=unique,frontier=records(ref),wall_ms=wall,cpu_ms=cpu)),flush=True)
    if name=="impossible-required":assert not ref and feasible==0
    elif not name.startswith("seed-"):assert ref and feasible>0
    if name=="distinct-allowances":
        # Later periods are dominated by the local schedule in this original case.
        assert any(v[3]>0 for v in ref) and any(v[6]>0 for v in ref)
        assert all(v[4]==0 and v[7]==0 for v in ref)
    if name=="distinct-period-neighbor":
        assert any(v[3]>0 for v in ref) and any(v[4]>0 for v in ref) and any(v[6]>0 for v in ref) and any(v[7]>0 for v in ref)
    if name=="equal-vector":
        assert len(ref)==1 and next(iter(ref.values()))=={"a":pos("local",0),"b":pos("local",1)}
    for width in (1,5,20,100):
        for aware in (False,True):
            (f,counts,found),wall,cpu=timed(search,r,width,aware)
            recovered=len(set(ref)&set(f))
            globally_dominated=sum(any(dominates(v,u) for v in ref) for u in f)
            assert recovered+globally_dominated==len(f),("non-reference vector",name,width,aware)
            assert all(not independent_errors(r,p) for p in f.values())
            # No candidate published if exact enumeration proves infeasibility.
            assert ref or not f
            if name=="narrow-trap" and aware:
                if width==1:assert not f and ref
                if width>=5:assert f
            if name=="required-closure" and aware:assert f
            if name=="equal-vector" and width>=20:assert f==ref
            print("SEARCH",json.dumps(dict(name=name,width=width,aware=aware,found_plans=found,
                status="candidates" if f else "no-complete-candidate",
                exact_vectors=len(ref),recovered=recovered,globally_dominated=globally_dominated,
                missed=len(ref)-recovered,frontier=records(f),counts=counts,wall_ms=wall,cpu_ms=cpu)),flush=True)
    assert r==before

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--mutant":targeted(sys.argv[2])
    else:
        targeted()
        for name,r in labelled():replay(name,r)
        for count,seeds in [(3,range(21,25)),(4,range(31,35))]:
            for seed in seeds:
                # Exact infeasibility is allowed in seeded cases, unlike labelled feasible cases.
                r=generated(seed,count)
                # Infeasible generated cases are valid tests; the reference determines feasibility.
                replay(f"seed-{count}-{seed}",r)
