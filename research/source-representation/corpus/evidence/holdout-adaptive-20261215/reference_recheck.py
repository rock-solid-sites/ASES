"""Post-hoc citation revalidation; never repairs missing or unshown source."""
import re
from reference_protocol import parse
from evidence_session import validate
def resolve(key,refs,path_ids,packet):
    if not isinstance(key,str):return None
    if key in refs:return refs[key]
    m=re.fullmatch(r"(f[1-9][0-9]*):([1-9][0-9]*)(?:-([1-9][0-9]*))?",key)
    if not m or m[1] not in path_ids:return None
    path=path_ids[m[1]];a=int(m[2]);b=int(m[3] or m[2])
    if b<a or b-a+1>40:return None
    rec=next((r for r in packet["source"] if r["path"]==path),None)
    if rec is None:return None
    sp=next((s for s in rec["spans"] if s["start"]<=a<=b<=s["end"]),None)
    if sp is None:return None
    return {"path":path,"start":a,"end":b,"quote":"\n".join(sp["text"].split("\n")[a-sp["start"]:b-sp["start"]+1])}
def reference_recheck(obj,refs,path_ids,packet):
    if not isinstance(obj,dict) or not isinstance(obj.get("claims"),list):
        return {"parseable":False,"valid":False,"claims":0,"citations":0,"valid_citations":0,"errors":["schema"]},[]
    claims=[];errors=[];count=good=0
    for i,c in enumerate(obj["claims"]):
        if not isinstance(c,dict) or set(c)!={"text","kind","refs"} or not isinstance(c["refs"],list) or not 1<=len(c["refs"])<=4:
            errors.append(f"claim {i} schema");continue
        citations=[]
        for k in c["refs"]:
            count+=1;x=resolve(k,refs,path_ids,packet)
            if x is None:errors.append(f"claim {i}: invalid reference");continue
            citations.append(x);good+=1
        claims.append({"text":c["text"],"kind":c["kind"],"citations":citations})
    v=validate({"claims":claims,"missing":[],"requests":[]},packet)
    v.update({"parseable":True,"claims":len(obj["claims"]),"citations":count,"valid_citations":good,"errors":errors+v["errors"]})
    v["valid"]=not v["errors"] and bool(claims)
    return v,claims
