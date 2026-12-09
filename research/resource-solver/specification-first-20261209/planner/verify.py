"""Qualification against actual unchanged planner/validator, not just final metric."""
import copy
import json
import sys
from collections import Counter
import portfolio_harness_v2 as original
from portfolio_harness_v0 import fixture
from portfolio_scenarios_v2 import scenario
from portfolio_oracle_v1 import validate
from test_portfolio_v2 import sample
from specialized import Prepared, solve, original_trace

def task(tid, modes=("local","cloud"), **kw):
    return dict(id=tid, project="p", duration=2, cpu=1, ram=1,
                deadline=8, value=1, modes=list(modes), deps=[], **kw)

def boundary():
    return dict(horizon=8,
        accounts={"a":{"credits":5,"reserve":1,"period":4}},
        environments={
            "local":{"cpu":2,"ram":2,"slots":1,"account":None},
            "cloud":{"cpu":4,"ram":4,"slots":2,"account":"a"},
            "cloud2":{"cpu":4,"ram":4,"slots":2,"account":"a"}},
        policy={"p":["a"],"q":[]}, tasks=[])

def make_state(prepared, plan):
    return prepared.rebuild(plan)

def offered(p, plan, tid):
    return [s.plan for s in p.options(make_state(p,plan),tid)]

def contains(d, plan, tid, env, start, expected, mutant=None):
    child={**plan,tid:{"env":env,"start":start}}
    assert (not validate(d,child))==expected, ("oracle",child,validate(d,child))
    actual=child in offered(Prepared(d,mutant),plan,tid)
    return actual, child

def check(d,plan,tid,env,start,expected):
    actual,child=contains(d,plan,tid,env,start,expected)
    assert actual==expected, (child,expected,actual)
    return child

def labelled():
    n=0
    d=boundary();d["tasks"]=[task("a"),task("b",("cloud2",))]
    # Period-local credit limit and two different environments sharing a payer.
    for t in d["tasks"]:
        t["mode_overrides"]={m:{"credits":2} for m in t["modes"]}
    p={"a":{"env":"cloud","start":0}}
    for st,expected in [(0,True),(2,True),(3,False),(4,True)]:
        check(d,p,"b","cloud2",st,expected);n+=1
    d["tasks"][1]["mode_overrides"]["cloud2"]["credits"]=3
    check(d,p,"b","cloud2",0,False);n+=1
    check(d,p,"b","cloud2",4,True);n+=1
    for mutant,case in [("reset",(3,False)),("credit",(0,False))]:
        # Reset mutation must not be masked by credit limit.
        md=copy.deepcopy(d)
        if mutant=="reset":
            md["tasks"][1]["mode_overrides"]["cloud2"]["credits"]=2
        actual,child=contains(md,p,"b","cloud2",*case,mutant)
        assert actual, (mutant,child)
        print("RED",mutant,validate(md,child))
    d=boundary();d["tasks"]=[task("a",("local",)),task("b",("local",))]
    p={"a":{"env":"local","start":0}}
    check(d,p,"b","local",1,False);n+=1
    check(d,p,"b","local",2,True);n+=1
    actual,child=contains(d,p,"b","local",1,False,"slot")
    assert actual; print("RED slot",validate(d,child))
    d["environments"]["local"]["slots"]=2
    d["tasks"][1]["cpu"]=2
    check(d,p,"b","local",1,False);n+=1
    d["tasks"][1]["cpu"]=1;d["tasks"][1]["ram"]=2
    check(d,p,"b","local",1,False);n+=1
    d["tasks"][1]["ram"]=1
    check(d,p,"b","local",1,True);n+=1
    d["tasks"][1].update(cpu=0,ram=0)
    check(d,p,"b","local",1,True);n+=1
    d=boundary();d["tasks"]=[task("a"),task("b",("local",))]
    d["tasks"][0]["mode_overrides"]={"cloud":{"duration":1}}
    d["tasks"][1]["deps"]=["a"]
    p={"a":{"env":"cloud","start":0}}
    check(d,{},"b","local",1,False);n+=1
    check(d,p,"b","local",0,False);n+=1
    check(d,p,"b","local",1,True);n+=1
    actual,child=contains(d,p,"b","local",0,False,"dependency")
    assert actual;print("RED dependency",validate(d,child))
    p={"a":{"env":"local","start":0}}
    check(d,p,"b","local",1,False);n+=1
    check(d,p,"b","local",2,True);n+=1
    d["tasks"][0]["project"]="q"
    check(d,{},"a","cloud",0,False);n+=1
    check(d,{},"a","local",0,True);n+=1
    d["tasks"][0]["mode_overrides"]["cloud"]["cpu"]=5
    d["tasks"][0]["project"]="p"
    check(d,{},"a","cloud",0,False);n+=1
    # Unsupported malformed/oversized domain takes original fallback; invalid snapshot/cycle fail.
    d=sample();d["horizon"]=257
    assert solve(d,"greedy")==original.greedy(d)
    d=sample();d["accounts"]["unused"]={"credits":-1}
    for fn in (lambda:original.greedy(d),lambda:solve(d,"greedy")):
        try:fn()
        except ValueError:pass
        else:raise AssertionError("invalid unused account accepted")
    d=sample();d["tasks"][0]["deps"]=["test"]
    for fn in (lambda:original.greedy(d),lambda:solve(d,"greedy")):
        try:fn()
        except ValueError:pass
        else:raise AssertionError("cycle accepted")
    d=sample();d["tasks"][0]["modes"]=["cloud"];p=Prepared(d)
    d["policy"]["p"]=[]
    assert p.solve("beam",10)[0] and solve(d,"beam",10)=={}
    print("LABELLED",n,"mutants",4)

def qualify(d, name, width):
    before=copy.deepcopy(d)
    counts={}
    for algorithm in ("greedy","beam"):
        expected,stages,oc=original_trace(d,algorithm,width)
        raw=original.greedy(d) if algorithm=="greedy" else original.beam(d,width)
        assert raw==expected and not validate(d,expected), (name,algorithm)
        counts[algorithm]={"baseline":dict(oc)}
        for retain in (False,True):
            p=Prepared(d)
            result,trace=p.solve(algorithm,width,retain,trace=True)
            assert trace==stages, (name,algorithm,retain,"candidate or retention order")
            assert result==expected, (name,algorithm,retain)
            assert not validate(d,result)
            counts[algorithm]["retained" if retain else "rebuild"]=dict(p.count)
            assert p.count["attempted"]==oc["attempted"]
            assert p.count["accepted"]==oc["accepted"]
        assert d==before, "input mutated"
    print("QUALIFY",json.dumps(dict(name=name,width=width,counts=counts),sort_keys=True))
    return counts

def main():
    labelled()
    d=sample();qualify(d,"sample",10)
    qualify(fixture(),"project-fixture",10)
    d=boundary();qualify(d,"empty",1)
    d=sample();d["tasks"][0]["modes"]=["cloud","cloud","local"]
    qualify(d,"duplicate-mode",10)
    d=sample();d["tasks"][0]["mode_overrides"]={"cloud":{"cpu":100}}
    d["tasks"][0]["modes"]=["cloud"]
    qualify(d,"skipped-parent",10)
    d=sample();d["accounts"]["a"]["credits"]=1;d["accounts"]["a"]["reserve"]=1
    qualify(d,"budget-shrink",10)
    d=sample();d["tasks"][0]["mode_overrides"]["cloud"]["duration"]=1
    qualify(d,"duration-change",10)
    for count,width,seeds in [(8,10,range(12)),(12,20,range(6)),(5,1,range(4))]:
        for seed in seeds:qualify(scenario(seed,count),f"scenario-{count}-{seed}",width)
    print("QUALIFICATION PASS")

def red(mutant):
    d=boundary()
    if mutant in ("reset","credit"):
        d["tasks"]=[task("a"),task("b",("cloud2",))]
        d["tasks"][0]["mode_overrides"]={"cloud":{"credits":2}}
        d["tasks"][1]["mode_overrides"]={"cloud2":{"credits":2 if mutant=="reset" else 3}}
        p={"a":{"env":"cloud","start":0}}
        eid,start="cloud2",3 if mutant=="reset" else 0
    elif mutant=="slot":
        d["tasks"]=[task("a",("local",)),task("b",("local",))]
        p={"a":{"env":"local","start":0}}
        eid,start="local",1
    elif mutant=="dependency":
        d["tasks"]=[task("a"),task("b",("local",))]
        d["tasks"][0]["mode_overrides"]={"cloud":{"duration":1}}
        d["tasks"][1]["deps"]=["a"]
        p={"a":{"env":"cloud","start":0}}
        eid,start="local",0
    else:
        raise ValueError("unknown mutant")
    actual,child=contains(d,p,"b",eid,start,False,mutant)
    assert not actual, ("BEHAVIOR",mutant,child,validate(d,child))

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--mutant":
        red(sys.argv[2])
    else:
        main()
