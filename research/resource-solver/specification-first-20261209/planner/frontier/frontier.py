"""Bounded advisory experiment: required closure, frozen placements, vector-valued ranking."""
from copy import deepcopy
from collections import Counter
from itertools import product
import json
import math
import time
from specialized import Prepared
from delayed import Delayed, Descriptor, plan_of
from portfolio_oracle_v1 import validate
import portfolio_harness_v2 as original

def canonical(plan):
    return json.dumps(plan, sort_keys=True, separators=(",",":"))

def preflight(req):
    if set(req)!={"snapshot","required","frozen","hard"}:raise ValueError("invalid request")
    d=req["snapshot"]
    if validate(d,{}):raise ValueError("invalid snapshot")
    order=original.order_tasks(d)
    tasks={t["id"]:t for t in d["tasks"]}
    required=req["required"];frozen=req["frozen"];hard=req["hard"]
    if (not isinstance(required,list) or any(type(t) is not str or t not in tasks for t in required)
        or len(set(required))!=len(required) or not isinstance(frozen,dict) or not isinstance(hard,dict)):
        raise ValueError("invalid required/frozen/hard")
    for t,deadline in hard.items():
        if t not in tasks or type(deadline) is not int or not 0<deadline<=d["horizon"]:
            raise ValueError("invalid hard deadline")
    for t,p in frozen.items():
        if (t not in tasks or not isinstance(p,dict) or set(p)!={"env","start"} or
            p["env"] not in tasks[t]["modes"] or type(p["start"]) is not int or not 0<=p["start"]<d["horizon"]):
            raise ValueError("invalid frozen placement")
    # Experiment domain has no cost-bearing local modes and no unknown override fields.
    for t in tasks.values():
        if type(t.get("value",0)) is not int or t.get("value",0)<0:raise ValueError("unsupported value")
        for e in t["modes"]:
            m=t.get("mode_overrides",{}).get(e,{})
            if not isinstance(m,dict) or set(m)-{"duration","cpu","ram","credits"}:
                raise ValueError("unsupported mode")
            if d["environments"][e].get("account") is None and m.get("credits",0)!=0:
                raise ValueError("unbound allowance")
    return order,tasks

def closure(req,mutant=None):
    _,tasks=preflight(req)
    out=set(req["required"])|set(req["frozen"])
    if mutant=="omit-closure":return out
    pending=list(out)
    while pending:
        for dep in tasks[pending.pop()]["deps"]:
            if dep not in out:
                out.add(dep);pending.append(dep)
    return out

def dimensions(d):
    return [(a,p) for a,v in sorted(d["accounts"].items()) for p in range((d["horizon"]+v.get("period",d["horizon"])-1)//v.get("period",d["horizon"]))]

def actual_metrics(req,p):
    # Independent from planner incremental State and Choice, authoritative raw task/mode lookup.
    d=req["snapshot"];tasks={t["id"]:t for t in d["tasks"]}
    # Alternative closure calculation: fixed-point over all task edges.
    mandatory=set(req["required"])|set(req["frozen"])
    while True:
        new=mandatory|{dep for t in mandatory for dep in tasks[t]["deps"]}
        if new==mandatory:break
        mandatory=new
    use=Counter();v=end=0
    for k,x in p.items():
        t=tasks[k];m=t.get("mode_overrides",{}).get(x["env"],{})
        duration=m.get("duration",t["duration"])
        finish=x["start"]+duration;end=max(end,finish)
        if finish<=t["deadline"]:v+=t.get("value",0)
        owner=d["environments"][x["env"]].get("account")
        if owner is not None:
            use[(owner,x["start"]//d["accounts"][owner].get("period",d["horizon"]))]+=m.get("credits",duration)
    return (-v,-len(set(p)-mandatory),end,*(use[k] for k in dimensions(d)))

def independent_errors(req,p,mutant=None):
    d=req["snapshot"];tasks={t["id"]:t for t in d["tasks"]}
    errors=validate(d,p)
    # Mandatory closure follows from required presence plus original oracle's dependency check.
    mandatory=set(req["required"])|set(req["frozen"])
    if mutant!="omit-required" and not mandatory<=set(p):errors.append("mandatory missing")
    if mutant!="ignore-frozen":
        for t,x in req["frozen"].items():
            if p.get(t)!=x:errors.append("frozen mismatch")
    if mutant!="ignore-hard":
        for t,limit in req["hard"].items():
            if t in p and t in tasks and isinstance(p[t],dict) and p[t].get("env") in d["environments"] and type(p[t].get("start")) is int:
                raw=tasks[t];duration=raw.get("mode_overrides",{}).get(p[t]["env"],{}).get("duration",raw["duration"])
                if p[t]["start"]+duration>limit:errors.append("hard deadline")
    return errors

def dominates(a,b):
    return all(x<=y for x,y in zip(a,b)) and any(x<y for x,y in zip(a,b))

def frontier(req,plans,mutant=None):
    unique={}
    for p in plans:
        if independent_errors(req,p):raise AssertionError("frontier received infeasible plan")
        v=actual_metrics(req,p)
        if mutant=="collapse-allowances":v=v[:3]+(sum(v[3:]),)
        prior=unique.get(v)
        if prior is None or canonical(p)<canonical(prior):unique[v]=p
    # Compute dominance only over final complete candidates.
    return {v:unique[v] for v in sorted(unique) if not any(dominates(u,v) for u in unique)}

def exact(req):
    preflight(req)
    d=req["snapshot"]
    domains=[]
    for t in d["tasks"]:
        choices=[None]
        for eid in sorted(set(t["modes"])):
            duration=t.get("mode_overrides",{}).get(eid,{}).get("duration",t["duration"])
            choices.extend(dict(env=eid,start=s) for s in range(d["horizon"]-duration+1))
        domains.append(choices)
    total=math.prod(len(c) for c in domains)
    if total>500000:raise ValueError("exact domain exceeds bounded experiment")
    # Full Cartesian enumeration; no Prepared constraints or candidate ordering reused.
    best={};feasible=0
    for choices in product(*domains):
        p={t["id"]:x for t,x in zip(d["tasks"],choices) if x is not None}
        if independent_errors(req,p):continue
        feasible+=1;v=actual_metrics(req,p)
        if v not in best or canonical(p)<canonical(best[v]):best[v]=p
    # Reference pairwise component comparison written independently of candidate frontier.
    result={}
    for v,p in best.items():
        if not any(u!=v and all(x<=y for x,y in zip(u,v)) for u in best):
            result[v]=p
    return result,total,feasible,len(best)

class Search(Delayed):
    def __init__(self,req,aware):
        self.req=deepcopy(req)
        super().__init__(self.req["snapshot"])
        self.mandatory=closure(self.req)
        self.axes=dimensions(self.data)
        self.aware=aware
        if aware:self.order=[t for t in self.order if t in self.mandatory]+[t for t in self.order if t not in self.mandatory]

    def vector(self,parent,c):
        v=parent.metric[0];optional=sum(t not in self.mandatory for t in parent.plan)
        end=max(parent.ends.values(),default=0);use=parent.credits
        if c is not None:
            v+=c.value;optional+=int(c.tid not in self.mandatory);end=max(end,c.end)
        return (-v,-optional,end,*(use.get(k,0)+(c.credits if c is not None and c.account_period==k else 0) for k in self.axes))

    def allowed(self,c):
        t=c.tid
        return (c.end<=self.req["hard"].get(t,self.horizon) and
                (t not in self.req["frozen"] or self.req["frozen"][t]=={"env":c.env,"start":c.start}))

    def enumerate_descriptors(self,states,tid,axis):
        ordinal=0
        def key(parent,c):
            v=self.vector(parent,c)
            return (v[axis],)+v[:axis]+v[axis+1:]+(canonical(plan_of(parent,c)),)
        for s in states:
            if not self.aware or tid not in self.mandatory:
                self.count["descriptors"]+=1
                yield Descriptor(s,None,key(s,None),ordinal);ordinal+=1
            if any(t not in s.ends for t in self.tasks[tid]["deps"]):continue
            for c in self.choices[tid]:
                self.count["attempted"]+=1
                if self.allowed(c) and self.fits(s,c):
                    self.count["descriptors"]+=1
                    yield Descriptor(s,c,key(s,c),ordinal);ordinal+=1

    def axis(self,axis,width):
        states=[self.empty()]
        for tid in self.order:
            selected=self.select(self.enumerate_descriptors(states,tid,axis),width,"stream")
            states=[s.parent if s.choice is None else self.extend(s.parent,s.choice) for s in selected]
            if not states:return []
        out=[]
        for s in states:
            # Baseline intentionally allows incomplete candidates but never publishes them.
            errs=independent_errors(self.req,s.plan)
            if errs:
                if self.aware:raise AssertionError(("required-aware final validation",errs,s.plan))
                continue
            assert self.vector(s,None)==actual_metrics(self.req,s.plan),"independent vector mismatch"
            out.append(s.plan)
        return out

def search(req,width,aware):
    if type(width) is not int or width<1:raise ValueError("invalid width")
    q=Search(req,aware)
    plans=[]
    for axis in range(3+len(q.axes)):
        plans.extend(q.axis(axis,width))
    f=frontier(req,plans)
    return f,dict(q.count),len({canonical(p) for p in plans})

def records(f):
    return [{"vector":list(v),"plan":p} for v,p in sorted(f.items())]
