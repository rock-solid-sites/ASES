"""Demand-directed materialization of the existing advisory search states."""
from dataclasses import dataclass
import heapq
import json
from specialized import Prepared, Unsupported
import portfolio_harness_v2 as original
from portfolio_oracle_v1 import validate

@dataclass(frozen=True, slots=True)
class Descriptor:
    parent: object
    choice: object
    key: tuple
    ordinal: int

def plan_of(parent,choice):
    if choice is None:
        return parent.plan
    return {**parent.plan,choice.tid:{"env":choice.env,"start":choice.start}}

def rank(parent,choice,algorithm,mutant=None):
    v,n,cost=parent.metric
    if choice is not None:
        v+=choice.value;n+=1;cost-=choice.credits
    if algorithm=="greedy":
        return choice.end,-v,-cost,choice.env
    plan=plan_of(parent,choice)
    if mutant=="numeric":
        tie=tuple((tid,p["env"],p["start"]) for tid,p in sorted(plan.items()))
    else:
        tie=json.dumps(plan,sort_keys=True)
    return -v,-n,-cost,tie

def selection_key(d,mutant=None):
    return d.key, -d.ordinal if mutant=="reverse-ties" else d.ordinal

class Delayed(Prepared):
    def descriptors(self,states,tid,algorithm,mutant=None):
        ordinal=0
        for parent in states:
            if algorithm=="beam" and mutant!="no-skip":
                self.count["descriptors"]+=1
                yield Descriptor(parent,None,rank(parent,None,algorithm,mutant),ordinal)
                ordinal+=1
            if algorithm=="beam" and not all(d in parent.ends for d in self.tasks[tid]["deps"]):
                continue
            self.count["attempted"]+=self.attempts[tid]
            self.count["static_rejected"]+=self.attempts[tid]-len(self.choices[tid])
            for c in self.choices[tid]:
                self.count["dynamic_checked"]+=1
                if self.fits(parent,c):
                    self.count["accepted"]+=1
                    self.count["descriptors"]+=1
                    yield Descriptor(parent,c,rank(parent,c,algorithm,mutant),ordinal)
                    ordinal+=1

    def select(self,iterator,width,method,mutant=None):
        key=lambda d:selection_key(d,mutant)
        if mutant=="first-width":
            # Deliberate defect: select initial candidates rather than top-ranked.
            out=[]
            for d in iterator:
                if len(out)<width:out.append(d)
            self.count["peak_queue"]=max(self.count["peak_queue"],len(out))
            return sorted(out,key=key)
        if method=="sort":
            ds=list(iterator)
            self.count["peak_queue"]=max(self.count["peak_queue"],len(ds))
            return sorted(ds,key=key)[:width]
        if method!="stream":
            raise ValueError("invalid method")
        # nsmallest maintains a bounded heap for generators. Explicit ordinals
        # preserve the original stable ordering even for identical JSON keys.
        # The counted queue is an upper bound, not Python's internal heap trace.
        seen=0
        def counted():
            nonlocal seen
            for d in iterator:
                seen+=1
                yield d
        out=heapq.nsmallest(width,counted(),key=key)
        self.count["peak_queue"]=max(self.count["peak_queue"],min(width,seen))
        return out

    def run(self,algorithm,width=100,method="stream",trace=False,mutant=None):
        if algorithm not in ("greedy","beam"):
            raise ValueError("invalid algorithm")
        if algorithm=="beam" and (type(width) is not int or width<1):
            raise ValueError("invalid beam width")
        states=[self.empty()]
        stages=[];ordinals=[]
        for tid in self.order:
            offered=[]
            iterator=self.descriptors(states,tid,algorithm,mutant)
            if trace:
                source=iterator
                def tapped():
                    for d in source:
                        offered.append(plan_of(d.parent,d.choice))
                        yield d
                iterator=tapped()
            chosen=self.select(iterator,1 if algorithm=="greedy" else width,method,mutant)
            if chosen:
                states=[]
                for d in chosen:
                    if d.choice is None:
                        self.count["selected_skips"]+=1
                        states.append(d.parent)
                    else:
                        self.count["selected_children"]+=1
                        states.append(self.extend(d.parent,d.choice))
            if trace:
                stages.append((tid,offered,[s.plan for s in states]))
                ordinals.append([d.ordinal for d in chosen])
        result=states[0].plan
        self.count["full_validation"]+=1
        if validate(self.data,result):
            raise AssertionError("independent final validator refused delayed plan")
        return result,stages,ordinals

def solve(snapshot,algorithm,width=100,method="stream"):
    try:
        p=Delayed(snapshot)
    except Unsupported:
        result=original.greedy(snapshot) if algorithm=="greedy" else original.beam(snapshot,width)
        if validate(snapshot,result):
            raise AssertionError("independent final validator refused baseline")
        return result
    return p.run(algorithm,width,method)[0]
