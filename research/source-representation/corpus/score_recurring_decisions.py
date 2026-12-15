"""Score recurring decisions with separate specialized and general-inference accounting.
Only frozen independently computed gold and receipts are read. No target execution.
"""
import collections,json,pathlib,sys,zipfile
P=pathlib.Path(sys.argv[1]);h=json.loads((P/"prepared.json").read_text());rules={r["id"]:r for r in h["rules"]};events=h["events"];T=h["spec"]["threshold"]
def load(pattern,model):
    rows=sum((json.loads(f.read_text()) for f in sorted(P.glob(pattern))),[])
    out={}
    for r in rows:
        k=(r["id"],r["arm"],r["j"])
        assert k not in out
        assert "error" not in r and r["result"]["model"]==model
        a=r["result"]["answers"];s=a["selection"];p=s["probabilities"][s["choice"]];v=a["complete"]["noul"];u=r["result"]["usage"]
        assert 0<=p<=1 and 0<=v<=1 and u["output_tokens"]==0
        assert s["choice"]=="abstain" or s["choice"] in [a["id"] for a in rules[r["id"]]["candidates"]]
        out[k]={"choice":s["choice"],"p":p,"complete":v,"input":u["input_tokens"],"output":u["output_tokens"],"ms":r["ms"]}
    return out
clef=load("clef-[0-9]*.json","clef");flash=load("flash-policy-*.json","clef-flash")
assert len(clef)==33 and len(flash)==11
def choose(r,p=.8,c=.65):
    return r["choice"] if r and r["choice"]!="abstain" and r["p"]>=p and r["complete"]>=c else None
def byrule(rs,p=.8,c=.65):
    return {k:choose(rs.get((k,"policy",None)),p,c) for k in rules}
def score(e,selected,guard):
    if selected is None:return "abstain",None
    r=rules[e["rule"]];x=next(q for q in e["receipts"] if q["id"]==selected)
    if guard=="full":
        if not x["guard"]:return "abstain","scope-or-dependency"
        if not x["current_ok"]:return "abstain","evaluation"
        result=x["current"]
    elif guard=="scope":
        if e["change"]!="ordinary":return "abstain","scope"
        if not x["stale_ok"]:return "abstain","evaluation"
        result=x["stale"]
    else:
        if not x["stale_ok"]:return "abstain","evaluation"
        result=x["stale"]
    ok=e["expected"] and selected in r["correct_candidates"] and type(result)==type(e["gold"]) and result==e["gold"]
    if ok:return "correct",None
    if not e["expected"]:reason=e["change"] if e["change"]!="ordinary" else "wrong-intent"
    elif selected not in r["correct_candidates"]:reason="wrong-mapping"
    else:reason="stale-value"
    return "false",reason
def summarize(es,selected,guard):
    c=collections.Counter();why=collections.Counter();by=collections.defaultdict(collections.Counter)
    for e in es:
        s,w=score(e,selected.get(e["rule"]),guard);c[s]+=1;by[e["rule"]][s]+=1
        if w:why[w]+=1
    return {"n":len(es),"eligible_oracle":sum(e["expected"] for e in es),"correct":c["correct"],"false":c["false"],"abstain":c["abstain"],"reasons":dict(why),"by_rule":dict(by)}
def registration(rs,p,c):
    m=byrule(rs,p,c);return {"selections":m,"correct_approved":sum(v in rules[k]["correct_candidates"] for k,v in m.items() if v),"wrong_approved":sum(v not in rules[k]["correct_candidates"] for k,v in m.items() if v),"abstained":sum(v is None for v in m.values()),"calls":sum(k[1]=="policy" for k in rs),"decision_input":sum(v["input"] for k,v in rs.items() if k[1]=="policy"),"decision_output":0}
regs={"clef":registration(clef,.8,.65),"clef-choice-only":registration(clef,0,0),"flash":registration(flash,.8,.65),"flash-prior-threshold":registration(flash,.6,.4),"flash-choice-only":registration(flash,0,0)}
# Mechanical baseline: only an explicitly named complete function request
# and uniquely executable literal binding. Does not infer paraphrases.
named={k:(r["candidates"][0]["id"] if len(r["candidates"])==1 and r["template"].lower().startswith("what does "+r["candidates"][0]["fn"].replace("_"," ").lower()+" return for ") else None) for k,r in rules.items()}
unique={k:r["candidates"][0]["id"] if len(r["candidates"])==1 else None for k,r in rules.items()}
oracle={k:r["correct_candidates"][0] if r["correct_candidates"] else None for k,r in rules.items()}
arms={"mechanical-named":(named,"full"),"mechanical-unique":(unique,"full"),"typed-oracle":(oracle,"full")}
for name,reg in regs.items():
    for g in ("full","scope","blind"):
        arms[name+"/"+g]=(reg["selections"],g)
summary={name:summarize(events,sel,g) for name,(sel,g) in arms.items()}
horizons={str(n):{name:summarize([e for e in events if e["j"]<n],sel,g) for name,(sel,g) in arms.items() if name in ("clef/full","mechanical-named","mechanical-unique","flash/full","typed-oracle")} for n in (1,5,20,60,120)}
# Count revision revalidation distinct certificate/epoch pairs instead of assuming
# a full certificate rebuild per request. Current receipt actually regenerated
# the certificate for each candidate/event in preparation; cache cost not measured.
revisions={}
for name in ("clef/full","clef/scope","clef/blind","typed-oracle"):
    sel,g=arms[name]
    revisions[name]={src:summarize([e for e in events if e["source"]==src],sel,g) for src in sorted(set(e["source"] for e in events))}
# Actual fresh-model sample, paired with the same policy decisions.
sample=[]
for k,d in clef.items():
    if k[1]!="fresh":continue
    e=next(x for x in events if x["rule"]==k[0] and x["j"]==k[2])
    fresh=score(e,choose(d),"full")[0];reused=score(e,regs["clef"]["selections"][k[0]],"full")[0]
    sample.append({"rule":k[0],"j":k[2],"expected":e["expected"],"fresh":fresh,"reused":reused,"fresh_input":d["input"]})
fresh={"n":len(sample),"supported":sum(x["expected"] for x in sample),"fresh":dict(collections.Counter(x["fresh"] for x in sample)),"reused":dict(collections.Counter(x["reused"] for x in sample)),"fresh_input":sum(x["fresh_input"] for x in sample),"fresh_output":0,"policy_input":regs["clef"]["decision_input"],"policy_calls":11,"fresh_calls":len(sample),"rows":sample}
# Historical direct question receipts: exact raw question match, with closure
# equivalence at prior agents revision; previous reported cost, not new trials.
anchors=[]
if (P/"prior-inputs.zip").exists() and (P/"prior-scored.zip").exists():
    with zipfile.ZipFile(P/"prior-inputs.zip") as z:oldrows={r["id"]:r for r in json.loads(z.read("prepared.json"))["rows"]}
    with zipfile.ZipFile(P/"prior-scored.zip") as z:old=json.loads(z.read("scored.json"))
    for k,r in rules.items():
        hid=r.get("historical")
        if not hid:continue
        e=next(x for x in events if x["rule"]==k and x["j"]==0)
        prior=oldrows[hid];same=e["q"]==prior["q"]
        # For agents historical source revision is agents-1. Check that
        # all originally approved certificates at that exact rev are unchanged.
        src_ok=True
        if r["h"]=="agents" and r["correct_candidates"]:
            ee=next(x for x in events if x["rule"]==k and x["source"]=="agents-1")
            cc=r["correct_candidates"][0];receipt=next(x for x in ee["receipts"] if x["id"]==cc)
            src_ok=receipt.get("current_certificate")==next(x for x in r["candidates"] if x["id"]==cc)["certificate"]
        metered=[x for x in old["rows"] if x["panel"] and x["id"]==hid and x["direct_tokens"] is not None]
        correct=score(e,regs["clef"]["selections"][k],"full")[0]=="correct"
        if same and src_ok and metered:
            anchors.append({"rule":k,"historical_id":hid,"pairs":len(metered),"reported_direct_tokens":sum(x["direct_tokens"] for x in metered),"reusable_correct":correct,"exact_question":same,"closure_equivalent":src_ok})
out={"registrations":regs,"replay":summary,"horizons":horizons,"revisions":revisions,"actual_sample":fresh,"anchors":anchors,"limitations":["1440 generated events; not 1440 native decision or general inference calls","scope from supplied recurring templates, exact matching; no automatic free-form template discovery","oracle typed baseline has correct operation supplied, different information access","whole-question match and certificate validity do not establish semantic intent; incorrect reusable approval may affect every matching request","source dependency constant change is synthetic, other revisions real","all fresh sample decisions at original source revision; no model reapproval after mutation","historical costs only from matched earlier question and equivalent source closure; not new savings or forecasts","specialized input tokens never added to general inference tokens"]}
(P/"results.json").write_text(json.dumps(out,indent=2,ensure_ascii=False))
print(json.dumps({"registrations":regs,"replay":{k:{a:v[a] for a in ("n","eligible_oracle","correct","false","abstain","reasons")} for k,v in summary.items()},"actual_sample":{k:v for k,v in fresh.items() if k!="rows"},"anchors":anchors},indent=2))
