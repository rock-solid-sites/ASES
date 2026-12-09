"""Explicit experiment profiles; advisory ranking is not admission."""
from dataclasses import replace
import json
import sys
import time
from pathlib import Path
from portfolio_oracle_v1 import validate
import portfolio_harness_v2 as original
from delayed import Delayed
from verify import boundary, task
# Reuse the prior project-derived adapter without modifying its fixture.
import importlib.util
p=Path(__file__).resolve().parent.parent/"project-derived"/"replay.py"
spec=importlib.util.spec_from_file_location("project_replay",p)
project=importlib.util.module_from_spec(spec);spec.loader.exec_module(project)

PROFILES=("legacy","completion-time","allowance-first")
def rank_values(value,count,credits,end,tie,profile):
    if profile=="legacy":return (-value,-count,credits,tie)
    if profile=="completion-time":return (-value,-count,end,credits,tie)
    if profile=="allowance-first":return (-value,-count,credits,end,tie)
    raise ValueError("explicit known objective profile required")

class Profiled(Delayed):
    def __init__(self,snapshot,profile):
        if profile not in PROFILES:raise ValueError("unknown profile")
        self.profile=profile
        super().__init__(snapshot)
    def descriptors(self,states,tid,algorithm,mutant=None):
        if algorithm!="beam":raise ValueError("profile experiment is beam only")
        for d in super().descriptors(states,tid,algorithm):
            negv,negn,credits,tie=d.key
            end=max(d.parent.ends.values(),default=0)
            if d.choice is not None:end=max(end,d.choice.end)
            yield replace(d,key=rank_values(-negv,-negn,credits,end,tie,self.profile))

def assessment(d,plan,required,mutant=None):
    missing=sorted(set(required)-set(plan))
    if validate(d,plan):raise AssertionError("independent feasibility refused plan")
    if missing and mutant!="omit-required":return {"status":"no-complete-candidate","missing":missing}
    return {"status":"candidate","missing":missing}

def independently_measure(d,p):
    tasks={t["id"]:t for t in d["tasks"]};value=credits=end=0
    for k,x in p.items():
        t=tasks[k];mode=t.get("mode_overrides",{}).get(x["env"],{})
        dur=mode.get("duration",t["duration"])
        finish=x["start"]+dur
        end=max(end,finish)
        if finish<=t["deadline"]:value+=t.get("value",0)
        credits+=mode.get("credits",dur if d["environments"][x["env"]].get("account") else 0)
    return dict(on_time_value=value,count=len(p),credits=credits,makespan=end)

def exact_key(d,p,profile):
    m=independently_measure(d,p)
    a=(-m["on_time_value"],-m["count"]);j=json.dumps(p,sort_keys=True)
    if profile=="legacy":return a+(m["credits"],j)
    if profile=="completion-time":return a+(m["makespan"],m["credits"],j)
    if profile=="allowance-first":return a+(m["credits"],m["makespan"],j)
    raise ValueError("unknown profile")

def all_feasible(d):
    # Tiny instances only. Exhaustive product of skip/placement domains; no planner pruning.
    import itertools
    domains=[]
    for t in d["tasks"]:
        opts=[None]
        for eid in sorted(t["modes"]):
            dur=t.get("mode_overrides",{}).get(eid,{}).get("duration",t["duration"])
            opts.extend({"env":eid,"start":s} for s in range(d["horizon"]-dur+1))
        domains.append(opts)
    for choices in itertools.product(*domains):
        p={t["id"]:v for t,v in zip(d["tasks"],choices) if v is not None}
        if not validate(d,p):yield p

def tiny(which):
    d=boundary();d["horizon"]=12
    d["tasks"]=[task("job",("local","cloud"))]
    t=d["tasks"][0]
    t.update(duration=3,deadline=12,mode_overrides={"cloud":{"duration":1,"credits":2}})
    if which=="impossible":
        t["cpu"]=100;t["mode_overrides"]["cloud"]["cpu"]=100
    if which=="tie":
        t["modes"]=["local"];t["duration"]=1;t["mode_overrides"]={}
    return d

def test(mutant=None):
    for name in ("tradeoff","impossible","tie"):
        d=tiny(name);plans=list(all_feasible(d))
        for profile in PROFILES:
            chosen=profile
            if mutant=="omit-time" and profile=="completion-time":chosen="legacy"
            if mutant=="swap-priority" and profile=="allowance-first":chosen="completion-time"
            p,_,_=Profiled(d,chosen).run("beam",100,"stream")
            expected=min(plans,key=lambda p:exact_key(d,p,profile))
            assert p==expected,("BEHAVIOR",mutant,name,profile,p,expected)
            a=assessment(d,p,{"job"},mutant)
            assert a["status"]==("no-complete-candidate" if name=="impossible" else "candidate"),("BEHAVIOR",mutant,name,profile,a)
            if name=="tradeoff":
                assert p["job"]["env"]==("cloud" if profile=="completion-time" else "local"),("BEHAVIOR",mutant,name,profile)
            if name=="tie":assert p["job"]["start"]==0
            print("TINY",json.dumps(dict(name=name,profile=profile,feasible=len(plans),plan=p,metrics=independently_measure(d,p),assessment=a)),flush=True)
    try:Profiled(tiny("tradeoff"),"unknown")
    except ValueError:pass
    else:raise AssertionError("unknown accepted")

def tripn():
    for name,cpu,ram,slots in [("tripn-4g",2000,4096,2),("tripn-8g",4000,8192,4)]:
        d=project.snapshot(cpu,ram,slots)
        required={t["id"] for t in d["tasks"]}
        from specialized import original_trace
        reference,stages,_=original_trace(d,"beam",5)
        g=original.greedy(d)
        assert not validate(d,g);assert project.independent(d,g)==independently_measure(d,g)["makespan"]
        print("PROJECT",json.dumps(dict(name=name,profile="greedy",metrics=independently_measure(d,g),assessment=assessment(d,g,required))),flush=True)
        for profile in PROFILES:
            q=Profiled(d,profile)
            p,trace,_=q.run("beam",5,"stream",True)
            if profile=="legacy":assert (p,trace)==(reference,stages)
            m=independently_measure(d,p)
            assert project.independent(d,p)==m["makespan"]
            times=[]
            for _ in range(7):
                start=time.perf_counter_ns();r,_,_=Profiled(d,profile).run("beam",5,"stream");elapsed=(time.perf_counter_ns()-start)/1e6
                assert r==p;times.append(elapsed)
            print("PROJECT",json.dumps(dict(name=name,profile=profile,metrics=m,assessment=assessment(d,p,required),plan=p,wall_ms=times)),flush=True)

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--mutant":test(sys.argv[2])
    else:test();tripn()
