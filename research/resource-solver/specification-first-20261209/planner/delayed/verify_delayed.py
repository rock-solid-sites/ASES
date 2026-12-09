"""Exact full search traces, stable selection ordinals and discriminating red controls."""
import copy
import json
import sys
from collections import Counter
from portfolio_harness_v0 import fixture
from portfolio_scenarios_v2 import scenario
from portfolio_oracle_v1 import validate
from test_portfolio_v2 import sample
import portfolio_harness_v2 as original
from specialized import original_trace, Prepared
from verify import boundary, task, labelled
from delayed import Delayed

def cases():
    yield "sample",sample(),10
    yield "project-fixture",fixture(),10
    yield "empty",boundary(),1
    d=sample();d["tasks"][0]["modes"]=["cloud","cloud","local"];yield "duplicate-mode",d,10
    d=sample();d["tasks"][0]["mode_overrides"]={"cloud":{"cpu":100}};d["tasks"][0]["modes"]=["cloud"];yield "skipped-parent",d,10
    d=sample();d["accounts"]["a"]["credits"]=1;d["accounts"]["a"]["reserve"]=1;yield "budget-shrink",d,10
    d=sample();d["tasks"][0]["mode_overrides"]["cloud"]["duration"]=1;yield "duration-change",d,10
    for count,width,seeds in [(8,10,range(12)),(12,20,range(6)),(5,1,range(4))]:
        for seed in seeds:yield f"scenario-{count}-{seed}",scenario(seed,count),width

def expected_selection(d,algorithm,width,stages):
    # Independently rank enumerated ordinary plans, retaining original stable ordinal.
    expected=[];child_count=0;skip_count=0
    for tid,offered,retained in stages:
        t=next(t for t in d["tasks"] if t["id"]==tid)
        if algorithm=="beam":
            ranked=sorted(enumerate(offered),key=lambda pair:(*(-v for v in original.metric(d,pair[1])),json.dumps(pair[1],sort_keys=True)))[:width]
        else:
            ranked=sorted(enumerate(offered),key=lambda pair:(pair[1][tid]["start"]+original.demand(t,pair[1][tid]["env"],d["environments"][pair[1][tid]["env"]].get("account"))[0],-original.metric(d,pair[1])[0],-original.metric(d,pair[1])[2],pair[1][tid]["env"]))[:1]
        assert [p for _,p in ranked]==retained if ranked else algorithm=="greedy"
        expected.append([i for i,_ in ranked])
        child_count+=sum(tid in p for _,p in ranked)
        skip_count+=sum(tid not in p for _,p in ranked)
    return expected,child_count,skip_count

def qualify(name,d,width):
    before=copy.deepcopy(d)
    counts={}
    for algorithm in ("greedy","beam"):
        p,stages,oc=original_trace(d,algorithm,width)
        assert p==(original.greedy(d) if algorithm=="greedy" else original.beam(d,width))
        ords,n,skips=expected_selection(d,algorithm,width,stages)
        counts[algorithm]={"baseline":dict(oc)}
        control=Prepared(d);r,trace=control.solve(algorithm,width,True,True)
        assert (r,trace)==(p,stages)
        counts[algorithm]["retained"]=dict(control.count)
        for method in ("sort","stream"):
            q=Delayed(d);r,trace,actual_ords=q.run(algorithm,width,method,True)
            assert (r,trace,actual_ords)==(p,stages,ords),(name,algorithm,method)
            assert q.count["state_copies"]==n==q.count["selected_children"]
            assert q.count["selected_skips"]==skips
            assert q.count["accepted"]==oc["accepted"] and q.count["attempted"]==oc["attempted"]
            assert not validate(d,r)
            if method=="stream":assert q.count["peak_queue"]<=(width if algorithm=="beam" else 1)
            counts[algorithm][method]=dict(q.count)
        assert d==before
    print("QUALIFY",json.dumps(dict(name=name,width=width,counts=counts),sort_keys=True),flush=True)

def tied():
    d=boundary();d["horizon"]=12
    d["tasks"]=[task("a",("local","local"))]
    d["tasks"][0].update(deadline=12,duration=1)
    return d

def targeted():
    d=tied();q=Delayed(d)
    p,trace,ords=q.run("beam",6,"stream",True)
    # All scheduled candidates have equal metric. JSON "10}" and "11}"
    # precede "1}" because the closing brace sorts after digits.
    starts=[x["a"]["start"] for x in trace[0][2]]
    assert starts==[0,0,10,10,11,11],starts
    assert ords[0]==[1,13,11,23,12,24],ords
    for width in (1,6,100):qualify("lexical-ties-"+str(width),d,width)
    d=boundary();d["environments"]["é"]=d["environments"]["local"].copy()
    d["tasks"]=[task("a\u00e9",("local","é")),task("z",("local","é"))]
    d["tasks"][0]["value"]=0;d["tasks"][1]["value"]=0
    qualify("unicode-and-tied-values",d,7)
    d=boundary();d["tasks"]=[task("a",("local",))]
    d["tasks"][0]["cpu"]=100
    qualify("skip-only",d,5)
    print("TARGETED PASS")

def red(mutant):
    d=tied();width=6
    if mutant=="no-skip":
        d=boundary();d["tasks"]=[task("a",("local",))]
        d["tasks"][0]["cpu"]=100
    p,stages,_=original_trace(d,"beam",width)
    ords,_,_=expected_selection(d,"beam",width,stages)
    q=Delayed(d)
    r,trace,actual=q.run("beam",width,"stream",True,mutant)
    assert (r,trace,actual)==(p,stages,ords),("BEHAVIOR",mutant,actual,ords)

def main():
    labelled()
    targeted()
    for args in cases():qualify(*args)
    print("QUALIFICATION PASS")

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--mutant":red(sys.argv[2])
    else:main()
