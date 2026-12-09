"""Advisory-only frozen suffix anticipation and diverse beam retention."""
from collections import defaultdict,deque,Counter
from frontier import Search, canonical, frontier, independent_errors, actual_metrics
from delayed import Descriptor,plan_of

class Refined(Search):
    def __init__(self,req,anticipate,diverse,mutant=None):
        super().__init__(req,True)
        self.anticipate=anticipate
        self.diverse=diverse
        self.fault=mutant
        self.fixed={}
        self.suffix={}
        self.fixed_possible=True
        if anticipate:
            for tid,p in self.req["frozen"].items():
                c=self.lookup.get((tid,p["env"],p["start"]))
                if c is None or not self.allowed(c):
                    self.fixed_possible=False
                else:self.fixed[tid]=c
            pending=self.empty()
            # Snapshot of resource occupancy of strictly later frozen choices.
            for tid in reversed(self.order):
                self.suffix[tid]=pending
                if tid in self.fixed:pending=self.extend(pending,self.fixed[tid])
            # Do not charge suffix construction to search child state count.
            self.count["suffix_state_copies"]=self.count.pop("state_copies",0)
            for e,rows in pending.loads.items():
                cap=self.cap[e]
                if any(any(x>y for x,y in zip(row,cap)) for row in rows):
                    self.fixed_possible=False
            if any(v>self.budget[k[0]] for k,v in pending.credits.items()):
                self.fixed_possible=False

    def anticipates(self,s,c):
        if not self.anticipate:return True
        future=self.suffix[c.tid]
        if self.fault=="double-count":
            # Intentional erroneous inclusion of current or already placed fixed choices.
            for tid,f in self.fixed.items():
                if tid==c.tid or tid in s.plan:
                    future=self.extend(future,f)
        if not future.plan:return True
        # Check all remaining frozen slots, not just the candidate's interval:
        # an earlier chosen parent could itself conflict with a fixed placement.
        for e in self.env:
            cap=self.cap[e]
            for tick,(a,b) in enumerate(zip(s.loads[e],future.loads[e])):
                add=(c.cpu,c.ram,1) if c.env==e and c.start<=tick<c.end else (0,0,0)
                v=tuple(a[i]+b[i]+add[i] for i in range(3))
                if any(v[i]>cap[i] for i in range(3) if not(self.fault=="omit-slot" and i==2)):
                    return False
        if self.fault!="omit-credit":
            for k in set(s.credits)|set(future.credits)|({c.account_period} if c.account_period is not None else set()):
                if s.credits.get(k,0)+future.credits.get(k,0)+(c.credits if c.account_period==k else 0)>self.budget[k[0]]:
                    return False
        if self.fault!="omit-precedence":
            for tid in future.plan:
                f=self.fixed[tid]
                if c.tid in self.tasks[tid]["deps"] and c.end>f.start:return False
                for dep in self.tasks[tid]["deps"]:
                    if dep in s.ends and s.ends[dep]>f.start:return False
        return True

    def enumerate_descriptors(self,states,tid,axis):
        # Base Search produces every feasible ordinary descriptor, preserving rank.
        for d in super().enumerate_descriptors(states,tid,axis):
            if d.choice is not None and not self.anticipates(d.parent,d.choice):
                self.count["anticipation_rejected"]+=1
                continue
            yield d

    def select(self,iterator,width,method,mutant=None):
        if not self.diverse or self.fault=="rank-only":
            out=super().select(iterator,width,method,mutant)
        else:
            ds=sorted(iterator,key=lambda d:(d.key,d.ordinal))
            self.count["peak_queue"]=max(self.count["peak_queue"],len(ds))
            seen=set();groups={}
            for d in ds:
                # Last element of key is canonical placement identity.
                identity=d.key[-1]
                if identity in seen:continue
                seen.add(identity)
                groups.setdefault(self.vector(d.parent,d.choice),deque()).append(d)
            self.count["distinct_plans"]+=len(seen)
            self.count["distinct_groups"]+=len(groups)
            self.count["duplicate_plans"]+=len(ds)-len(seen)
            out=[]
            # Preserve rank within groups. Rotate the nonempty groups until width.
            queue=deque(groups.values())
            while queue and len(out)<width:
                g=queue.popleft();out.append(g.popleft())
                if g:queue.append(g)
        self.count["max_retained"]=max(self.count["max_retained"],len(out))
        return out

    def axis(self,axis,width):
        if not self.fixed_possible:return []
        return super().axis(axis,width)

def solve(req,width,anticipate,diverse):
    q=Refined(req,anticipate,diverse)
    plans=[]
    for axis in range(3+len(q.axes)):
        plans.extend(q.axis(axis,width))
    return frontier(req,plans),dict(q.count),len({canonical(p) for p in plans})

def witness(req,p):
    """Replay a known complete reference representative in exact search order."""
    q=Refined(req,True,False)
    assert q.fixed_possible
    assert not independent_errors(req,p)
    s=q.empty()
    for tid in q.order:
        if tid not in p:continue
        placement=p[tid]
        c=q.lookup[tid,placement["env"],placement["start"]]
        assert q.allowed(c) and q.fits(s,c) and q.anticipates(s,c),("lost exact witness",tid,p)
        s=q.extend(s,c)
    assert s.plan==p and q.vector(s,None)==actual_metrics(req,p)
