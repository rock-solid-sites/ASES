"""Score frozen natural-question plans against independently specified intent.
No target execution or import. Provider outputs are untrusted data."""
import collections,hashlib,inspect,json,pathlib,sys,zipfile
from literal_applicability import Module,Abstain,canon,ck,val,evaluate
from natural_applicability import judge
P=pathlib.Path
D=P(sys.argv[1])
with zipfile.ZipFile(D/"inputs.zip") as z:
    H=json.loads(z.read("prepared.json"))
    modules={}
    for h,m in H["source_meta"].items():
        raw=z.read(h+".py.txt")
        assert hashlib.sha256(raw).hexdigest()==m["sha256"]
        modules[h]=Module(raw.decode())
with zipfile.ZipFile(D/"answer-trials.zip") as z:
    trials={}
    for n in z.namelist():
        if n.count("--")==2 and (n.endswith("--plan.json") or n.endswith("--direct.json")):
            x=json.loads(z.read(n))
            key=x["route"],x["id"],x["arm"]
            assert key not in trials
            trials[key]=x
PANEL={"join-name","join-custom","quote-natural","flatten","suffix","changed-binding","missing-conjunction","unicode","byte-count","split","split-string","ambiguous"}
def count(v):return collections.Counter(canon(x) for x in v)
def evaluate_plan(t,x):
    out={"status":"transport-or-output-failure","certificate_grade":"abstain","strict_grade":"abstain","default_grade":"abstain"}
    if not x.get("complete"):return out
    a=x.get("parsed")
    if a=={"abstain":True}:out["status"]="explicit-abstain";return out
    try:
        ck(type(a)is dict and set(a)=={"function","args","kwargs"},"plan-shape")
        f,args,kwargs=a["function"],a["args"],a["kwargs"]
        ck(type(f)is str and type(args)is list and type(kwargs)is dict and all(type(k)is str for k in kwargs),"plan-types")
        eligible={v["function"] for v in H["catalogue"][t["h"]] if v["eligible"]}
        ck(f in eligible,"not-admitted-catalogue-member")
        for v in args+list(kwargs.values()):val(v)
        mod=modules[t["h"]];cert=mod.admit(f)
        try:b=cert["signatures"][f].bind(*args,**kwargs)
        except TypeError:raise Abstain("argument-binding")
        supplied=dict(b.arguments)
        value,trace=evaluate(cert,f,args,kwargs)
        b.apply_defaults()
        p={"function":f,"bound":dict(b.arguments),"answer":value,"certificate":cert["id"],"trace":trace}
        g=judge(t,p)
        ls=[v["value"] for v in t["literals"]]
        strict=count(supplied.values())==count(ls)
        remain=count(ls);defaults=[];default_ok=True
        for k,v in supplied.items():
            vkey=canon(v)
            if remain[vkey]:remain[vkey]-=1
            else:
                default=cert["signatures"][f].parameters[k].default
                if default is inspect.Parameter.empty or canon(default)!=vkey:default_ok=False
                else:defaults.append(k)
        default_ok=default_ok and not any(remain.values())
        out.update({"status":"executable","proposal":p,"certificate_grade":g,"strict_grade":g if strict else "abstain","default_grade":g if default_ok else "abstain","literal_grounded":strict,"default_normalized":default_ok,"default_arguments_removed":defaults})
    except (Abstain,TypeError,ValueError,KeyError,OverflowError) as e:out.update({"status":"rejected","reason":type(e).__name__+":"+str(e)[:200]})
    return out
def cost(rec):
    u=rec.get("usage")
    return u["total_tokens"] if isinstance(u,dict) and type(u.get("total_tokens"))is int else None
rows=[]
for t in H["rows"]:
    for name in sorted({k[0] for k in trials}):
        plan=trials[name,t["id"],"plan"];direct=trials[name,t["id"],"direct"];g=evaluate_plan(t,plan)
        rows.append({"route":name,"id":t["id"],"panel":t["id"] in PANEL,"expected_exact":"gold" in t,"supported":bool(t.get("fn") and not t.get("unsupported")),"grammar":t["grammar_grade"],"lexical":t["lexical_grade"],"plan":g,"plan_text":plan.get("answer"),"direct_text":direct.get("answer"),"direct_exact":direct.get("exact_correct",False) if "gold" in t else None,"plan_complete":plan.get("complete",False),"direct_complete":direct.get("complete",False),"plan_tokens":cost(plan),"direct_tokens":cost(direct),"plan_http":plan.get("http"),"direct_http":direct.get("http")})
def summarize(rs):
    measured=[r for r in rs if r["plan_tokens"] is not None and r["direct_tokens"] is not None]
    out={"pairs":len(rs),"both_metered":len(measured),"both_complete":sum(r["plan_complete"] and r["direct_complete"] for r in rs),"supported":sum(r["supported"] for r in rs),"plan_status":dict(collections.Counter(r["plan"]["status"] for r in rs)),"direct_exact_correct":sum(r["direct_exact"] is True for r in rs),"direct_exact_total":sum(r["expected_exact"] for r in rs),"metered_plan_tokens":sum(r["plan_tokens"] for r in measured),"metered_direct_tokens":sum(r["direct_tokens"] for r in measured)}
    for k in ("certificate_grade","strict_grade","default_grade"):
        out[k]={"grades":dict(collections.Counter(r["plan"][k] for r in rs)),
          "hybrid_reported_tokens":sum(r["plan_tokens"]+(r["direct_tokens"] if r["plan"][k]=="abstain" else 0) for r in measured),
          "oracle_correct_only_tokens":sum(r["plan_tokens"]+(r["direct_tokens"] if r["plan"][k]!="correct" else 0) for r in measured),
          "strict_grammar_then_planner_tokens":sum(0 if r["grammar"]=="correct" else r["plan_tokens"]+(r["direct_tokens"] if r["plan"][k]=="abstain" else 0) for r in measured)}
    out["grammar_direct_fallback_tokens"]=sum(r["direct_tokens"] for r in measured if r["grammar"]!="correct")
    out["lexical_direct_fallback_tokens"]=sum(r["direct_tokens"] for r in measured if r["lexical"]=="abstain")
    out["exact_pairs_metered"]=sum(r["expected_exact"] for r in measured)
    out["plan_saving_even_when_correct"]=sum(r["plan"]["strict_grade"]=="correct" and r["plan_tokens"]<r["direct_tokens"] for r in measured)
    return out
summary={"all":summarize(rows),"panel":summarize([r for r in rows if r["panel"]]),"by_route":{name:summarize([r for r in rows if r["panel"] and r["route"]==name]) for name in sorted({r["route"] for r in rows})},"mechanical":{"grammar":dict(collections.Counter(t["grammar_grade"] for t in H["rows"])),"lexical":dict(collections.Counter(t["lexical_grade"] for t in H["rows"]))},"notes":["Only final metered pairs contribute to cost comparisons; earlier rate-limit attempts have missing usage and are retained separately.","Hybrid uses observed direct fallback calls; no independently sampled hybrid.","Certificate validity and literal grounding do not prove user intention; oracle-correct-only is a counterfactual lower bound, not a deployable verifier.","Default normalization is posthoc after observing explicit default proposals.","Explanatory answers not independently graded."]}
(D/"scored.json").write_text(json.dumps({"summary":summary,"rows":rows},ensure_ascii=False,indent=2))
print(json.dumps(summary,indent=2))
