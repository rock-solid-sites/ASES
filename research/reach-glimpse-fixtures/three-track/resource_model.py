"""Finite-state counterexample search: state cells, not arbitrary BEAM programs."""
import itertools,json
VALUES=(-1,0,1,37)
OPS=[(r,k,v) for r in (0,1) for k in ("read","put") for v in (VALUES if k=="put" else (None,))]
def apply(state,op):
    r,k,v=op
    out=list(state)
    if k=="read":
        result=out[r];out[r]=-1
    else:
        result=None;out[r]=v
    return tuple(out),result
def commute(state,a,b):
    s1,oa=apply(state,a);s1,ob=apply(s1,b)
    s2,pb=apply(state,b);s2,pa=apply(s2,a)
    return (s1,oa,ob)==(s2,pa,pb)
counts={"distinct_pairs":0,"distinct_failures":0,"same_pairs":0,"same_failures":0}
witness=None
for s in itertools.product(VALUES,repeat=2):
    for a,b in itertools.product(OPS,repeat=2):
        p="distinct" if a[0]!=b[0] else "same"
        counts[p+"_pairs"]+=1
        if not commute(s,a,b):
            counts[p+"_failures"]+=1
            if p=="same" and witness is None:witness={"state":s,"operations":[a,b]}
assert counts["distinct_failures"]==0 and counts["same_failures"]>0
print(json.dumps({"finite_model":counts,"same_resource_witness":witness,"scope":"two abstract state cells; finite values; outputs indexed by action identity, not chronological order; not arbitrary actor semantics"},indent=2))
