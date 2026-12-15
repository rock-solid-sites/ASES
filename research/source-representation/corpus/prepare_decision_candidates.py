"""Enumerate mechanically admissible literal calls before consulting a decision model.
No target imports/execution. This operates only on the archived module snapshots.
"""
import ast,inspect,itertools,json,pathlib,re,sys,zipfile,time
from literal_applicability import Module,Abstain,val,evaluate,canon
P=pathlib.Path(sys.argv[1])
r=json.loads((P/"retrieval-results.json").read_text())
with zipfile.ZipFile(P/"prior.zip") as z:
    h=json.loads(z.read("prepared.json"))
    mods={k:Module(z.read(k+".py.txt").decode()) for k in h["catalogue"]}
def literals(q):
    out=[];i=0
    pattern=re.compile(r'''(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|-?\d+(?![\w]))''')
    while i<len(q):
        if q[i]=="[":
            depth=1;j=i+1;quote=None;esc=False
            while j<len(q) and depth:
                c=q[j]
                if quote:
                    if esc:esc=False
                    elif c=="\\":esc=True
                    elif c==quote:quote=None
                elif c in "'\"":quote=c
                elif c=="[":depth+=1
                elif c=="]":depth-=1
                j+=1
            if depth:return None
            s=q[i:j]
        else:
            m=pattern.match(q,i)
            if not m:i+=1;continue
            if i and q[i-1].isalnum() and (q[i].isdigit() or q[i] in "-'"):i+=1;continue
            if i>=2 and q[i].isdigit() and q[i-1]=="-" and q[i-2].isalnum():i+=1;continue
            s=m.group();j=m.end()
        try:v=val(ast.literal_eval(s))
        except (ValueError,SyntaxError,TypeError,Abstain):return None
        if type(v) not in (int,str,list):return None
        out.append(v);i=j
    return out
def typed(v,a):
    return (a=="str" and type(v)is str) or (a=="int" and type(v)is int) or (a in ("Sequence[str]","list[str]") and type(v)is list and all(type(x)is str for x in v))
def candidate(t,card,values):
    c=mods[card["h"]].admit(card["function"]);f=c["defs"][card["function"]];sig=c["signatures"][card["function"]]
    annotations={a.arg:ast.unparse(a.annotation) if a.annotation else "" for a in f.args.args+f.args.kwonlyargs}
    params=list(sig.parameters);seen=set();out=[]
    if values is None or not values or len(values)>3 or len(params)>6 or len(values)>len(params):return out
    for names in itertools.permutations(params,len(values)):
        kw=dict(zip(names,values))
        if not all(typed(v,annotations[k]) for k,v in kw.items()):continue
        try:b=sig.bind(**kw);b.apply_defaults();result,trace=evaluate(c,card["function"],[],kw)
        except (Abstain,ValueError,TypeError):continue
        identity=canon(dict(b.arguments))
        if identity in seen:continue
        seen.add(identity)
        out.append({"fn":card["function"],"bound":dict(b.arguments),"answer":result,"certificate":c["id"],"description":card["enriched"],"trace":trace})
    return out
rows=[]
for t in r["rows"]:
    start=time.perf_counter_ns();values=literals(t["q"]);choices=[]
    for card in r["cards"]:
        if not card["eligible"] or card["h"]!=t["h"]:continue
        choices.extend(candidate(t,card,values))
    choices.sort(key=lambda x:(x["fn"],canon(x["bound"])))
    assert len(choices)<=16
    for i,c in enumerate(choices):c["id"]="c"+str(i+1)
    rank=next(x for x in r["rankings"]["bge/enriched/module"] if x["id"]==t["id"])["order"]
    top=rank[:3]
    def good(c):return bool(t.get("fn") and not t.get("unsupported") and c["fn"]==t["fn"] and canon(c["bound"])==canon(t["expected_bound"]) and canon(c["answer"])==canon(t["gold"]))
    rows.append({**t,"literal_values":values,"candidates":choices,"top3":top,"top_candidates":[c["id"] for c in choices if c["fn"] in top],"correct_candidates":[c["id"] for c in choices if good(c)],"elapsed_ns":time.perf_counter_ns()-start})
(P/"candidates.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
for split in ("calibration","holdout"):
    rs=[t for t in rows if t["split"]==split];positive=[t for t in rs if t["fn"] and not t["unsupported"]]
    print(split,"cases",len(rs),"supported",len(positive),"full recall",sum(bool(t["correct_candidates"]) for t in positive),"top3 recall",sum(bool(set(t["correct_candidates"])&set(t["top_candidates"])) for t in positive),"total candidates",sum(len(t["candidates"]) for t in rs),"top candidates",sum(len(t["top_candidates"]) for t in rs),"no candidates",sum(not t["candidates"] for t in rs),"negative with candidates",sum(bool(t["candidates"]) for t in rs if t not in positive))
print("total_ms",sum(t["elapsed_ns"] for t in rows)/1e6)
