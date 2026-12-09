"""Advisory-only specialization of the existing portfolio planner's search."""
from dataclasses import dataclass
from copy import deepcopy
from collections import Counter
import json
import portfolio_harness_v2 as original
from portfolio_oracle_v1 import validate

class Unsupported(ValueError):
    pass

@dataclass(frozen=True, slots=True)
class Choice:
    tid: str
    env: str
    start: int
    end: int
    cpu: int
    ram: int
    account_period: tuple | None
    credits: int
    value: int

@dataclass(frozen=True, slots=True)
class State:
    plan: dict
    ends: dict
    loads: dict
    credits: dict
    metric: tuple

class Prepared:
    def __init__(self, snapshot, mutant=None):
        self.data = deepcopy(snapshot)
        d = self.data
        self.count = Counter()
        self.mutant = mutant
        self.count["full_validation"] += 1
        if validate(d, {}):
            raise ValueError("invalid snapshot")
        self.order = original.order_tasks(d)
        self.tasks = {t["id"]: t for t in d["tasks"]}
        self.env = d["environments"]
        self.horizon = d["horizon"]
        self.cap = {e: (v["cpu"],v["ram"],v["slots"]) for e,v in self.env.items()}
        self.budget = {a:v["credits"]-v.get("reserve",0) for a,v in d["accounts"].items()}
        self.choices = {}
        self.lookup = {}
        self.attempts = {}
        # Bounded qualification domain. Out-of-domain inputs use the unchanged planner.
        if self.horizon > 256 or any(not isinstance(v,list) or any(type(a) is not str for a in v) for v in d["policy"].values()):
            raise Unsupported("snapshot outside specialization domain")
        for tid,t in self.tasks.items():
            if type(t.get("value",0)) is not int or not isinstance(t.get("mode_overrides",{}),dict):
                raise Unsupported("unsupported value or overrides")
            opts = []
            attempts = 0
            for eid in sorted(t["modes"]):
                env = self.env[eid]
                owner = env.get("account")
                mode = t.get("mode_overrides",{}).get(eid,{})
                if not isinstance(mode,dict):
                    raise Unsupported("unsupported mode")
                dur = mode.get("duration",t["duration"])
                cpu = mode.get("cpu",t["cpu"])
                ram = mode.get("ram",t["ram"])
                credits = mode.get("credits",dur if owner else 0)
                if any(type(x) is not int for x in (dur,cpu,ram,credits)):
                    raise Unsupported("unsupported demand type")
                # The original enumerates nonpositive mode durations but rejects them all.
                if dur <= 0 or min(cpu,ram,credits)<0:
                    raise Unsupported("unsupported negative demand")
                for start in range(self.horizon-dur+1):
                    attempts += 1
                    end = start+dur
                    if cpu>env["cpu"] or ram>env["ram"]:
                        continue
                    ap = None
                    if owner is not None:
                        if owner not in d["policy"].get(t["project"],[]):
                            continue
                        period = d["accounts"][owner].get("period",self.horizon)
                        if start//period != (end-1)//period and mutant!="reset":
                            continue
                        ap = (owner,start//period)
                    c = Choice(tid,eid,start,end,cpu,ram,ap,credits,
                               t.get("value",0) if end<=t["deadline"] else 0)
                    opts.append(c)
                    self.lookup[tid,eid,start] = c
            self.choices[tid] = tuple(opts)
            self.attempts[tid] = attempts

    def empty(self):
        return State({}, {}, {e:((0,0,0),)*self.horizon for e in self.env}, {}, (0,0,0))

    def fits(self,s,c):
        deps=self.tasks[c.tid]["deps"]
        if any(d not in s.ends for d in deps):
            return False
        if self.mutant!="dependency" and any(s.ends[d]>c.start for d in deps):
            return False
        if c.account_period is not None and self.mutant!="credit":
            if s.credits.get(c.account_period,0)+c.credits>self.budget[c.account_period[0]]:
                return False
        cpu,ram,slots=self.cap[c.env]
        return all(a+c.cpu<=cpu and b+c.ram<=ram and (self.mutant=="slot" or k+1<=slots)
                   for a,b,k in s.loads[c.env][c.start:c.end])

    def extend(self,s,c):
        self.count["state_copies"] += 1
        plan={**s.plan,c.tid:{"env":c.env,"start":c.start}}
        ends={**s.ends,c.tid:c.end}
        loads=s.loads.copy()
        old=loads[c.env]
        loads[c.env]=old[:c.start]+tuple((a+c.cpu,b+c.ram,k+1) for a,b,k in old[c.start:c.end])+old[c.end:]
        used=s.credits.copy()
        if c.account_period is not None:
            used[c.account_period]=used.get(c.account_period,0)+c.credits
        value,n,cost=s.metric
        return State(plan,ends,loads,used,(value+c.value,n+1,cost-c.credits))

    def rebuild(self,plan):
        self.count["parent_rebuilds"]+=1
        s=self.empty()
        for tid,p in plan.items():
            c=self.lookup[tid,p["env"],p["start"]]
            s=self.extend(s,c)
        return s

    def options(self,s,tid):
        self.count["attempted"]+=self.attempts[tid]
        self.count["static_rejected"]+=self.attempts[tid]-len(self.choices[tid])
        for c in self.choices[tid]:
            self.count["dynamic_checked"]+=1
            if self.fits(s,c):
                self.count["accepted"]+=1
                yield self.extend(s,c)

    def solve(self, algorithm, width=100, retain=True, trace=False):
        if algorithm not in ("greedy","beam"):
            raise ValueError("invalid algorithm")
        if algorithm=="beam" and (type(width) is not int or width<1):
            raise ValueError("invalid beam width")
        stages=[]
        states=[self.empty()]
        for tid in self.order:
            if algorithm=="greedy":
                parent=states[0] if retain else self.rebuild(states[0].plan)
                proposals=list(self.options(parent,tid))
                if trace: offered=[p.plan for p in proposals]
                if proposals:
                    states=[min(proposals,key=lambda s:(s.ends[tid],-s.metric[0],-s.metric[2],s.plan[tid]["env"]))]
                if trace: stages.append((tid,offered,[s.plan for s in states]))
            else:
                proposals=[]
                for state in states:
                    parent=state if retain else self.rebuild(state.plan)
                    proposals.append(parent)
                    if all(d in parent.ends for d in self.tasks[tid]["deps"]):
                        proposals.extend(self.options(parent,tid))
                if trace: offered=[p.plan for p in proposals]
                proposals.sort(key=lambda s:(*(-v for v in s.metric),json.dumps(s.plan,sort_keys=True)))
                states=proposals[:width]
                if trace: stages.append((tid,offered,[s.plan for s in states]))
        result=states[0].plan
        self.count["full_validation"]+=1
        if validate(self.data,result):
            raise AssertionError("independent final validator refused specialized plan")
        return result,stages

def solve(snapshot,algorithm,width=100,retain=True):
    try:
        p=Prepared(snapshot)
    except Unsupported:
        result=original.greedy(snapshot) if algorithm=="greedy" else original.beam(snapshot,width)
        if validate(snapshot,result):
            raise AssertionError("independent final validator refused baseline")
        return result
    return p.solve(algorithm,width,retain)[0]

def original_trace(snapshot,algorithm,width):
    """Instrument the original control's exact stage construction, not timed."""
    if validate(snapshot,{}):
        raise ValueError("invalid snapshot")
    tasks={t["id"]:t for t in snapshot["tasks"]}
    states=[{}]
    stages=[]
    counts=Counter(full_validation=1)
    for tid in original.order_tasks(snapshot):
        t=tasks[tid]
        def options(p):
            for eid in sorted(t["modes"]):
                duration,_=original.demand(t,eid,snapshot["environments"][eid].get("account"))
                for start in range(snapshot["horizon"]-duration+1):
                    counts["attempted"]+=1
                    counts["full_validation"]+=1
                    proposal={**p,tid:{"env":eid,"start":start}}
                    if not validate(snapshot,proposal):
                        counts["accepted"]+=1
                        yield proposal
        if algorithm=="greedy":
            proposals=list(options(states[0]))
            offered=list(proposals)
            if proposals:
                states=[min(proposals,key=lambda p:(p[tid]["start"]+original.demand(t,p[tid]["env"],snapshot["environments"][p[tid]["env"]].get("account"))[0],-original.metric(snapshot,p)[0],-original.metric(snapshot,p)[2],p[tid]["env"]))]
        else:
            proposals=[]
            for p in states:
                proposals.append(p)
                if set(t["deps"])<=set(p):
                    proposals.extend(options(p))
            offered=list(proposals)
            proposals.sort(key=lambda p:(*(-v for v in original.metric(snapshot,p)),json.dumps(p,sort_keys=True)))
            states=proposals[:width]
        stages.append((tid,offered,list(states)))
    counts["full_validation"]+=1
    assert not validate(snapshot,states[0])
    return states[0],stages,counts
