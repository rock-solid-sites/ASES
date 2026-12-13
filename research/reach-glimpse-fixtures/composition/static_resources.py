"""Bounded allocation/alias analysis; explicitly modeled fresh allocation, no concurrency/FFI.

Abstract bindings are finite allocation-site sets or unknown. A singleton is
definite alias only when the site represents a unique allocation in the scope.
Two independent symbolic choices are deliberately overapproximated.
"""
import itertools,json,pathlib,sys
UNKNOWN=None
def may_join(a,b):
    return None if a is None or b is None else a|b
def alias_class(a,b,unique):
    if a is None or b is None:return "unknown"
    if not a&b:return "disjoint"
    if len(a)==len(b)==1 and a==b and next(iter(a)) in unique:return "same"
    return "may_alias"
def decision(a,b,op1,op2,unique):
    rel=alias_class(a,b,unique)
    if rel=="disjoint":return "commutes"
    # Only same known resource plus identical non-destructive observation is
    # admitted here. Reads in this actor model are destructive, not pure reads.
    if rel=="same" and op1==op2 and op1[0]=="put":return "commutes"
    return "not_established"
VALUES=(-1,0,1)
def apply(state,r,op):
    state=list(state)
    k,v=op
    if k=="read":value=state[r];state[r]=-1
    else:value=None;state[r]=v
    return tuple(state),value
def commutes(state,r,s,a,b):
    s1,x=apply(state,r,a);s1,y=apply(s1,s,b)
    s2,y2=apply(state,s,b);s2,x2=apply(s2,r,a)
    return (s1,x,y)==(s2,x2,y2)
# Concrete assignments enumerate exact allocation instances. Repeated site L
# denotes two distinct allocations, unlike unique sites A and B.
unique={"A","B"}
site_instances={"A":{0},"B":{1},"L":{2,3}}
all_instances={0,1,2,3,4}
def concretize(x):
    return all_instances if x is None else set().union(*(site_instances[k] for k in x))
A=frozenset({"A"});B=frozenset({"B"});L=frozenset({"L"})
pairs={
 "separate_allocations":(A,B,[(0,1)]),
 "alias_assignment":(A,A,[(0,0)]),
 "branch_join":(may_join(A,B),A,[(0,0),(1,0)]),
 "independent_branch_sets":(may_join(A,B),may_join(A,B),list(itertools.product((0,1),repeat=2))),
 "correlated_same_branch":(may_join(A,B),may_join(A,B),[(0,0),(1,1)]),
 "repeated_allocation_site":(L,L,[(2,3),(2,2),(3,3)]),
 "unknown_parameter":(UNKNOWN,A,[(r,0) for r in all_instances]),
 "branch_disjoint_from_loop_site":(may_join(A,B),L,list(itertools.product((0,1),(2,3)))),
}
ops=[("read",None),("put",0),("put",1)]
results=[];concrete_checks=0
for name,(a,b,assignments) in pairs.items():
    assert set(assignments)<=set(itertools.product(concretize(a),concretize(b)))
    for op1,op2 in itertools.product(ops,repeat=2):
        inferred=decision(a,b,op1,op2,unique)
        outcomes=[]
        for state in itertools.product(VALUES,repeat=5):
            for r,s in assignments:
                outcomes.append(commutes(state,r,s,op1,op2));concrete_checks+=1
        actual=all(outcomes)
        assert inferred!="commutes" or actual,(name,op1,op2)
        results.append({"case":name,"alias":alias_class(a,b,unique),"ops":[op1,op2],"analysis":inferred,"exhaustive_commutes":actual,"counterexample_exists":not actual})
assert alias_class(L,L,unique)=="may_alias"
assert alias_class(UNKNOWN,A,unique)=="unknown"
assert alias_class(may_join(A,B),A,unique)=="may_alias"
# Negative control: treating all allocation-site singletons as must-alias
# would be false for repeated site L; treating branch join as disjoint from A
# is false for the (A,A) concrete assignment.
assert (2,3) in pairs["repeated_allocation_site"][2]
assert not commutes((-1,)*5,0,0,("read",None),("put",1))
summary={"pairs":len(results),"concrete_checks":concrete_checks,"safe_admissions":sum(r["analysis"]=="commutes" for r in results),"unsafe_admissions":sum(r["analysis"]=="commutes" and not r["exhaustive_commutes"] for r in results),"conservative_abstentions":sum(r["analysis"]=="not_established" and r["exhaustive_commutes"] for r in results),"counterexample_cases":sum(r["counterexample_exists"] for r in results)}
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
report={"summary":summary,"cases":results,"scope":"finite concrete assignments and five cells, allocation freshness specified by model; not static Gleam/BEAM points-to proof"}
(out/"static-resource-report.json").write_text(json.dumps(report,indent=2));print(json.dumps(summary,indent=2))
