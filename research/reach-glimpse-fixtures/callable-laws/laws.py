"""Independent finite operational model of restricted callable-chain elimination.

Observation = return/failure, callback trace and state. Named references are
pure and non-observable in the admitted model. Escape/identity observation,
effectful reference creation and partiality require different contracts.
"""
import itertools,json,pathlib,sys
def ev(e,env,state,trace,ref_effect=False):
    k,*a=e
    if k=="lit":return a[0],state
    if k=="var":return env[a[0]],state
    if k=="ref":
        if ref_effect:trace.append(("reference",a[0]));state+=1
        return ("callable",a[0]),state
    if k=="effect":
        trace.append(("arg",a[0]));return a[0],state+1
    if k=="let":
        n,r,b=a;v,state=ev(r,env,state,trace,ref_effect)
        return ev(b,{**env,n:v},state,trace,ref_effect)
    if k=="call":
        f,state=ev(a[0],env,state,trace,ref_effect)
        x,state=ev(a[1],env,state,trace,ref_effect)
        target=f[1];trace.append(("invoke",target,x))
        if target=="partial" and x==0:raise ValueError("partial")
        return x+(10 if target=="left" else 20),state+x
    if k=="direct":
        # Independent direct invocation semantics: argument evaluated once.
        target,arg=a;x,state=ev(arg,env,state,trace,ref_effect)
        trace.append(("invoke",target,x))
        if target=="partial" and x==0:raise ValueError("partial")
        return x+(10 if target=="left" else 20),state+x
    if k=="seq":
        _,state=ev(a[0],env,state,trace,ref_effect)
        return ev(a[1],env,state,trace,ref_effect)
    raise AssertionError(e)
def obs(e,state,ref_effect=False):
    trace=[]
    try:v,s=ev(e,{},state,trace,ref_effect);return ("ok",v,s,trace)
    except ValueError:return ("failure",trace)
def contains(t,n):
    return isinstance(t,tuple) and (t==("var",n) or any(contains(x,n) for x in t[1:]))
def normalize(e,reference_pure=True):
    if not reference_pure:return None
    aliases={};chain=[];t=e
    while t[0]=="let":
        _,n,r,t=t
        if n in aliases:return None
        if not chain and r[0]=="ref":target=r[1]
        elif chain and r==("var",chain[-1]):target=aliases[chain[-1]]
        else:return None
        aliases[n]=target;chain.append(n)
    if not chain or t[0]!="call" or t[1]!=("var",chain[-1]):return None
    if any(contains(t[2],n) for n in chain):return None
    return ("direct",aliases[chain[-1]],t[2])
def chain(target,n,arg):
    expr=("call",("var",f"g{n-1}"),arg)
    for i in reversed(range(n)):
        expr=("let",f"g{i}",("ref",target) if i==0 else ("var",f"g{i-1}"),expr)
    return expr
checked=0
for target,n,arg,state in itertools.product(("left","right","partial"),range(1,6),[("lit",x) for x in range(-2,3)]+[("effect",x) for x in range(-2,3)],range(3)):
    expr=chain(target,n,arg);direct=normalize(expr)
    assert direct is not None and obs(expr,state)==obs(direct,state)
    checked+=1
# Invalid rewrite candidates, each has explicit mechanically checkable reason.
bad={
"shadow":("let","g",("ref","left"),("let","g",("ref","right"),("call",("var","g"),("lit",1)))),
"duplicate":("let","g",("ref","left"),("seq",("call",("var","g"),("lit",1)),("call",("var","g"),("lit",1)))),
"escape":("let","g",("ref","left"),("var","g")),
"alias_in_argument":("let","g",("ref","left"),("call",("var","g"),("var","g"))),
"effectful_setup":("let","g",("seq",("effect",1),("ref","left")),("call",("var","g"),("lit",1))),
}
assert all(normalize(e) is None for e in bad.values())
expr=chain("left",1,("effect",1));assert normalize(expr,False) is None
# Actual counterexample when a rule incorrectly ignores observable reference creation.
assert obs(expr,0,True)!=obs(normalize(expr),0,True)
assert obs(bad["shadow"],0)!=obs(("direct","left",("lit",1)),0)
assert obs(bad["duplicate"],0)!=obs(("direct","left",("lit",1)),0)
report={"admitted_observation_comparisons":checked,"mismatches":0,"rejected_preconditions":list(bad)+["observable_reference_creation"],"counterexamples":["observable reference creation","shadow","duplicate"],"scope":"finite model of fresh linear aliases, pure named references, one invocation, argument effects and failure trace; failure state not observed; no arbitrary Gleam or reference identity theorem"}
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);(out/"laws.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
