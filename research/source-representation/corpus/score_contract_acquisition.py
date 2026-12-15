"""Score actual contract authoring and review receipts against frozen independent references."""
import collections,json,pathlib,sys,math
D=pathlib.Path(sys.argv[1]);H=json.loads((D/"prepared.json").read_text());W=json.loads((D/"witness-prepared.json").read_text());claims={c["id"]:c for c in H["spec"]["claims"]}
def load(folder):
    a=collections.defaultdict(list)
    for f in (D/folder).glob("*--*--*--*.json"):
        r=json.loads(f.read_text());a[(r["route"],r["id"],r["arm"])].append(r)
    return {k:sorted(v,key=lambda x:x["attempt"]!="first")[-1] for k,v in a.items()},sum(a.values(),[])
def costs(rs):
    u=[r["usage"] for r in rs if isinstance(r.get("usage"),dict) and type(r["usage"].get("total_tokens"))is int]
    return {"calls":len(rs),"metered":len(u),"input":sum(x.get("prompt_tokens",0) for x in u),"output":sum(x.get("completion_tokens",0) for x in u),"tokens":sum(x["total_tokens"] for x in u),"reasoning_reported":sum((x.get("completion_tokens_details") or {}).get("reasoning_tokens",0) or 0 for x in u),"reported_cost":sum(float(x.get("cost",0) or 0) for x in u)}
def label(r):return (r.get("answer") or "").strip() if r.get("complete") else None
def scope_valid(p):
    if type(p)is not dict or set(p)!={"decision","units"} or type(p["units"])is not list:return False
    if p["decision"]=="defer":return p["units"]==[]
    if p["decision"]!="retain" or not p["units"]:return False
    ids=[]
    for a in p["units"]:
        if type(a)is not dict or set(a)!={"id","mode"} or a["id"] not in H["index"]["base"] or a["mode"] not in ("body","full"):return False
        ids.append(a["id"])
    return len(set(ids))==len(ids)
def scope_eval(p,rs,anchor):
    selected=p["units"]
    replay=[]
    for r in rs:
        reused=p["decision"]=="retain" and all(H["index"][anchor][a["id"]][a["mode"]]==H["index"][r["epoch"]][a["id"]][a["mode"]] for a in selected)
        replay.append({"epoch":r["epoch"],"truth":r["truth"],"reused":reused})
    return {"n":len(replay),"correct":sum(r["reused"] and r["truth"] for r in replay),"false":sum(r["reused"] and not r["truth"] for r in replay),"abstain":sum(not r["reused"] for r in replay),"rows":replay}
def native(pattern):
    out={}
    for f in sorted(D.glob(pattern)):
        for r in json.loads(f.read_text()):
            x=r["result"];assert x["model"]=="clef" and x["usage"]["output_tokens"]==0
            s=x["answers"]["selection"];v=s["choice"];out[r["author"],r["id"]]={"choice":v,"p":s["probabilities"][v],"input":x["usage"]["input_tokens"],"output":0}
    return out
a,raw=load("trials");w,wraw=load("witness-trials")
N=native("clef-[0-9]*.json");WN=native("witness-clef-[0-9]*.json")
scope=[]
for (m,k,arm),r in a.items():
    if arm!="author":continue
    c=claims[k];p=r.get("parsed");valid=scope_valid(p);ids={x["id"] for x in p["units"]} if valid else set()
    correct=valid and (p["decision"]=="defer" if c.get("unknown") else p["decision"]=="retain" and set(c["required"])<=ids)
    other="nemotron" if m=="beam" else "beam";rev=a.get((other,k,"review"),{})
    s={"author":m,"id":k,"valid":valid,"correct":correct,"missing":sorted(set(c["required"])-ids),"proposal":p,"general_review":label(rev),"native":N.get((m,k)),"author_cost":costs([r]),"review_cost":costs([rev]) if rev else None}
    if valid and not c.get("unknown"):
        rs=[x for x in H["rows"] if x["id"]==k];s["base"]=scope_eval(p,rs,"base");s["reanchored_head"]=scope_eval(p,[x for x in rs if x["epoch"]!="head"],"head")
    scope.append(s)
atoms={a["id"]:a for a in W["atoms"]}
def witness_valid(p):
    if type(p)is not dict or set(p)!={"decision","atoms","orders"} or type(p["atoms"])is not list or type(p["orders"])is not list:return False
    if p["decision"]=="defer":return p["atoms"]==[] and p["orders"]==[]
    if p["decision"]!="retain" or not p["atoms"]:return False
    ids=p["atoms"]
    if any(type(i)is not str or i not in atoms for i in ids) or len(ids)!=len(set(ids)):return False
    for order in p["orders"]:
        if type(order)is not list or len(order)<2 or any(type(i)is not str or i not in ids for i in order) or len(set(order))!=len(order):return False
        if len({atoms[i]["unit"] for i in order})!=1 or any(atoms[i]["kind"]!="top" for i in order):return False
    # Reject cyclic ordering constraints.
    edges={(x,y) for o in p["orders"] for x,y in zip(o,o[1:])}
    closure=set(edges)
    for k in ids:
        closure|={(x,y) for x,z in list(closure) for zz,y in list(closure) if z==k==zz}
    return not any(x==y for x,y in closure)
def order_covers(p,req):
    e={(x,y) for o in p["orders"] for x,y in zip(o,o[1:])}
    for k in p["atoms"]:e|={(x,y) for x,z in list(e) for zz,y in list(e) if z==k==zz}
    return all((x,y) in e for x,y in zip(req,req[1:]))
def witness_eval(p,rs):
    out=[]
    for r in rs:
        z=W["positions"][r["epoch"]];reuse=p["decision"]=="retain" and all(z[i] is not None for i in p["atoms"]) and all(all(z[x] is not None and z[y] is not None and z[x]<z[y] for x,y in zip(o,o[1:])) for o in p["orders"])
        out.append({"epoch":r["epoch"],"truth":r["truth"],"reused":reuse})
    return {"n":len(out),"correct":sum(r["reused"] and r["truth"] for r in out),"false":sum(r["reused"] and not r["truth"] for r in out),"abstain":sum(not r["reused"] for r in out),"rows":out}
witness=[]
for (m,k,arm),r in w.items():
    if arm!="author":continue
    p=r.get("parsed");valid=witness_valid(p);missing=sorted(set(W["required"][k])-set(p["atoms"] if valid else []));oc=valid and (k!="dispatch" or order_covers(p,W["order"]));correct=valid and p["decision"]=="retain" and not missing and oc
    other="nemotron" if m=="beam" else "beam";rev=w.get((other,k,"review"),{})
    s={"author":m,"id":k,"valid":valid,"correct":correct,"missing":missing,"order_covers":oc,"proposal":p,"general_review":label(rev),"native":WN.get((m,k)),"author_cost":costs([r]),"review_cost":costs([rev]) if rev else None}
    if valid:s["replay"]=witness_eval(p,[x for x in W["rows"] if x["id"]==k])
    witness.append(s)
def review_stats(rs,kind):
    def pred(r):
        if kind=="general":return r["general_review"]
        v=r["native"];return v["choice"].upper() if v else None
    return {"n":len(rs),"correct":sum(pred(r)==("ACCEPT" if r["correct"] else "REJECT") for r in rs),"false_accept":sum(pred(r)=="ACCEPT" and not r["correct"] for r in rs),"false_reject":sum(pred(r)=="REJECT" and r["correct"] for r in rs),"unknown_or_unavailable":sum(pred(r) not in ("ACCEPT","REJECT") for r in rs)}
def aggregate(rs,replay,gate):
    out=[]
    for r in rs:
        if replay not in r:continue
        if gate=="general" and r["general_review"]!="ACCEPT":continue
        if gate=="native" and (not r["native"] or r["native"]["choice"]!="accept"):continue
        if gate=="reference" and not r["correct"]:continue
        out.append(r[replay])
    return {"admitted_contracts":len(out),"correct":sum(r["correct"] for r in out),"false":sum(r["false"] for r in out),"abstain_in_admitted":sum(r["abstain"] for r in out),"n_admitted":sum(r["n"] for r in out)}
direct=[]
for (m,k,arm),r in a.items():
    if arm!="direct":continue
    claim,epoch=k.split("@");t=next(x for x in H["panel"] if x["id"]==claim and x["epoch"]==epoch);direct.append({"route":m,"id":k,"expected":"TRUE" if t["truth"] else "FALSE","label":label(r),"correct":label(r)==("TRUE" if t["truth"] else "FALSE"),"cost":costs([r])})
res={"scope":scope,"witness":witness,"direct":direct,"general_costs":{g:{arm:costs([r for r in rs if r["arm"]==arm]) for arm in arms} for g,rs,arms in [("scope",raw,("author","review","direct")),("witness",wraw,("author","review"))]},"native_costs":{"scope":{"calls":len(N),"input":sum(x["input"] for x in N.values()),"output":0},"witness":{"calls":len(WN),"input":sum(x["input"] for x in WN.values()),"output":0}},"review_stats":{g:{k:review_stats(rs,k) for k in ("general","native")} for g,rs in (("scope",scope),("witness",witness))},"replays":{g:{k:aggregate(rs,replay,k) for k in ("raw","general","native","reference")} for g,rs,replay in (("scope_base",scope,"base"),("scope_reanchored_head",scope,"reanchored_head"),("witness",witness,"replay"))},"reference":{"scope":sum(x["required_equal"] for x in H["rows"]),"scope_n":len(H["rows"]),"witness":sum(x["reference_witness"] for x in W["rows"]),"witness_n":len(W["rows"])},"notes":["Reanchoring at head is a counterfactual after independently re-establishing the original truth at head; not automatic reuse. Both direct models correctly answered head claims. Synthetic controls not production rates.","Scope and witness authors see original source catalogue only, not heldout mutations. Witness follow-up designed after initial scope results. Hand-authored independent required scope/atoms and limited grammar, no blind discovery of arbitrary semantic proof.","Model approval is experimental, no production authority; runtime claim defer not counted as bypass.","No specialized input added to general inference tokens. No claim realized recurring savings or complete cost of manual benchmark and compiler authoring."]}
(D/"results.json").write_text(json.dumps(res,indent=2))
print(json.dumps({k:v for k,v in res.items() if k not in ("scope","witness","direct")},indent=2))
