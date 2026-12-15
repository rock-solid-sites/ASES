"""Frozen recurring decisions: prepare admissible symbolic bindings and future event receipts.
Target source is parsed and interpreted by the previous restricted evaluator, never imported.
"""
import ast,hashlib,inspect,itertools,json,pathlib,random,re,shutil,sys,time
from literal_applicability import Module,Abstain,evaluate,canon
from prepare_applicability_history import fetch
P=pathlib.Path;HERE=P(__file__).resolve().parent
S=json.loads((HERE/"recurring-decision-cases.json").read_text())
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def render(t,values):return t.format(**{k:json.dumps(v,ensure_ascii=False,separators=(", ",": ")) for k,v in values.items()})
def match(rule,q):
    # Exact literal grammar; JSON strings can contain arbitrary suffix-looking text.
    # Never normalize or discard extra natural-language premises.
    i=0;v={};parts=re.split(r"(\{[a-z]+\})",rule["template"])
    try:
        for p in parts:
            if p.startswith("{") and p.endswith("}"):
                k=p[1:-1];a,n=json.JSONDecoder().raw_decode(q[i:]);i+=n
                if not valid(a,rule["types"][k]):return None
                if k in v and v[k]!=a:return None
                v[k]=a
            else:
                if not q.startswith(p,i):return None
                i+=len(p)
    except (ValueError,IndexError):return None
    return v if i==len(q) and set(v)==set(rule["types"]) else None
def valid(v,t):
    return t=="str" and type(v)is str or t=="int" and type(v)is int or t=="list[str]" and type(v)is list and all(type(x)is str for x in v)
def out_ok(v,t):
    return t=="any" or t=="string" and type(v)is str or t=="integer" and type(v)is int or t=="boolean" and type(v)is bool or t=="pair" and type(v)is list and len(v)==2 and all(type(x)is int for x in v)
def oracle(r,v,bytes_per_token):
    x=v["x"];k=r["kind"]
    if k=="join":
        d=v.get("y",", ");f=v.get("z","or")
        return "" if not x else x[0] if len(x)==1 else d.join(x[:-1])+" "+f+" "+x[-1]
    if k=="quote":return "'"+x+"'"
    if k=="text-count":return (len(x.encode("utf-8"))+bytes_per_token-1)//bytes_per_token
    if k=="byte-count":return (max(x,0)+bytes_per_token-1)//bytes_per_token
    if k=="split":return [x//2,x-x//2]
    if k=="leap":return x%4==0 and (x%100!=0 or x%400==0)
    return None
def compatible(typ,ann):
    return not ann or (typ=="str" and ann=="str") or (typ=="int" and ann=="int") or (typ=="list[str]" and ann in ("Sequence[str]","list[str]"))
def candidate_list(rule,mod,catalogue):
    slots=list(rule["types"]);out=[]
    for k in catalogue:
        if not k["eligible"]:continue
        f=mod.admit(k["name"]);fn=f["defs"][k["name"]];sig=f["signatures"][k["name"]]
        params=list(sig.parameters)
        if len(params)>6 or len(params)<len(slots):continue
        anns={a.arg:ast.unparse(a.annotation) if a.annotation else "" for a in fn.args.args+fn.args.kwonlyargs}
        for pp in itertools.permutations(params,len(slots)):
            mapping=dict(zip(pp,slots))
            if not all(compatible(rule["types"][v],anns[p]) for p,v in mapping.items()):continue
            kw={p:rule["sample"][v] for p,v in mapping.items()}
            try:
                sig.bind(**kw);value,trace=evaluate(f,k["name"],[],kw)
            except (Abstain,ValueError,TypeError):continue
            if not out_ok(value,rule["output"]):continue
            out.append({"fn":k["name"],"map":mapping,"certificate":f["id"],"source":ast.unparse(fn),"constants":f["description"]["constants"]})
    out.sort(key=lambda c:(c["fn"],canon(c["map"])))
    # Refuse ambiguous explosion instead of choosing an unqualified subset.
    if len(out)>16:return [],"too-many-candidates:"+str(len(out))
    for i,c in enumerate(out):c["id"]="c"+str(i+1)
    return out,None
def sample(rule,j,rng):
    if j==0:return rule["sample"]
    seq=["","a","O'Reilly","é🙂","a\\b","red","[x]","2024","a\"b","line\nbreak","plus","; "]
    v={}
    for k,t in rule["types"].items():
        if t=="str":v[k]=rng.choice(seq)+("" if j%4==0 else str(j))
        elif t=="list[str]":v[k]=[rng.choice(seq)+str(j) for _ in range(j%5)]
        else:v[k]=rng.choice([-9,-1,0,1,3,4,5,7,9,16,17,1900,2000,2024,2100,2400,10000])+ (j//11 if j%3 else 0)
    # Valid calendar arguments for unsupported weekday controls; no claimed exact result.
    if rule["kind"]=="unsupported":v={"x":2000+j%100,"y":1+j%12,"z":1+j%28}
    return v
def main():
    o=P(sys.argv[1]).resolve();o.mkdir(parents=True,exist_ok=False);mods={};catalogue={};sources=[]
    for h,c in S["sources"].items():
        for j,rev in enumerate(c["revs"]):
            root=o/("git-"+h+"-"+str(j));raw,oid=fetch(c["repo"],rev,c["path"],root);shutil.rmtree(root)
            text=raw.decode();name=h+"-"+str(j);mods[name]=Module(text);(o/(name+".py.txt")).write_bytes(raw)
            sources.append({"key":name,"repo":c["repo"],"rev":rev,"path":c["path"],"git_blob":oid,"sha256":hashlib.sha256(raw).hexdigest()})
        m=mods[h+"-0"];rows=[]
        for f in m.tree.body:
            if not isinstance(f,ast.FunctionDef):continue
            r={"name":f.name,"signature":ast.unparse(f.args),"doc":ast.get_docstring(f) or ""}
            try:a=m.admit(f.name);r.update(eligible=True,certificate=a["id"])
            except Abstain as e:r.update(eligible=False,reason=str(e))
            rows.append(r)
        catalogue[h]=rows
    old=(o/"agents-2.py.txt").read_text();assert old.count("APPROX_BYTES_PER_TOKEN = 4")==1
    new=old.replace("APPROX_BYTES_PER_TOKEN = 4","APPROX_BYTES_PER_TOKEN = 2")
    mods["agents-mutated"]=Module(new);(o/"agents-mutated.py.txt").write_text(new)
    sources.append({"key":"agents-mutated","synthetic":True,"based_on":"agents-2","sha256":sha(new),"change":"APPROX_BYTES_PER_TOKEN=4 -> 2"})
    rng=random.Random(S["seed"]);rules=[];events=[]
    for r in S["rules"]:
        c,reason=candidate_list(r,mods[r["h"]+"-0"],catalogue[r["h"]])
        good=[x["id"] for x in c if x["fn"]==r["gold"] and x["map"]==r.get("bind")]
        # Gold is independent of model selection and used only in evaluation.
        assert not r["gold"] or len(good)==1,(r["id"],"missing expected proposal",reason,[x["fn"] for x in c])
        rules.append({**r,"candidates":c,"correct_candidates":good,"candidate_reason":reason})
        for j in range(S["events_per_rule"]):
            v=sample(r,j,rng);q=render(r["template"],v);assert match(r,q)==v
            change="ordinary"
            if j%20==18:q="Assume I replaced the helper with a custom implementation. "+q;change="altered-premise"
            if j%20==19:q+=" Also explain the reasoning.";change="extra-obligation"
            src=r["h"]+"-0"
            if r["h"]=="agents":
                src="agents-"+str(min(j//30,2))
                if 90<=j<105:src="agents-mutated"
            m=mods[src];bound=match(r,q);assert (bound is not None)==(change=="ordinary")
            in_domain=all(lo<=v[k]<=hi for k,(lo,hi) in r.get("bounds",{}).items())
            if change=="ordinary" and not in_domain:change="out-of-domain"
            expected=bool(r["gold"] and change=="ordinary")
            gold=oracle(r,v,2 if src=="agents-mutated" else 4) if expected else None
            # Capture exact independent evaluation at each current source and stale
            # evaluation from the admitted original certificate. Results may differ.
            receipts=[]
            for a in c:
                kw={p:v[s] for p,s in a["map"].items()}
                rr={"id":a["id"],"guard":False,"current":None,"stale":None,"current_ok":False,"stale_ok":False}
                try:
                    ac=m.admit(a["fn"]);rr["current_certificate"]=ac["id"]
                    rr["guard"]=bound is not None and in_domain and ac["id"]==a["certificate"]
                    value,trace=evaluate(ac,a["fn"],[],kw);rr["current"]=value;rr["current_ok"]=True
                except (Abstain,TypeError,ValueError) as e:rr["error"]=str(e)
                try:
                    ac=mods[r["h"]+"-0"].admit(a["fn"]);rr["stale"],_=evaluate(ac,a["fn"],[],kw);rr["stale_ok"]=True
                except (Abstain,TypeError,ValueError):pass
                receipts.append(rr)
            if expected:
                rr=next(x for x in receipts if x["id"]==good[0]);assert rr["current_ok"] and canon(rr["current"])==canon(gold),(r["id"],j,gold,rr)
            events.append({"rule":r["id"],"j":j,"q":q,"values":v,"source":src,"change":change,"expected":expected,"gold":gold,"receipts":receipts})
    # Exact current-revision baseline and stale-projection controls above are
    # independent of actual native decisions. The later scorer does not use gold to route.
    out={"spec":S,"sources":sources,"catalogue":catalogue,"rules":rules,"events":events}
    (o/"prepared.json").write_text(json.dumps(out,ensure_ascii=False,separators=(",",":")))
    print(json.dumps({"catalogue":{k:{"all":len(v),"admitted":sum(x["eligible"] for x in v)} for k,v in catalogue.items()},"rules":[{"id":r["id"],"candidates":len(r["candidates"]),"gold_count":len(r["correct_candidates"]),"reason":r["candidate_reason"]} for r in rules],"events":len(events),"positive":sum(e["expected"] for e in events)},ensure_ascii=False))
if __name__=="__main__":main()
