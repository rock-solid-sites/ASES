#!/usr/bin/env python3
"""Question-only planners; no source, gold controls or packet passed to inference."""
import concurrent.futures as cf,json,pathlib,sys,time,re
from question_plan import plan_prompt,admit
from discovery_session import parse
P=pathlib.Path;root=P(sys.argv[1])
s=(root/"transport.py").read_text();a=s.index('archive=root/');b=s.index('W="',a);s=s[:a]+s[b:];s=s[:s.index('def run(name,slot):')]
exec(compile(s,"transport.py","exec"))
out=root/"plans";out.mkdir(exist_ok=True)
K="https://ai-gateway.kilo.ai/api/v1"
routes["nemotron"]=(K,"nvidia/nemotron-3.5-lightning:free",None,None,"zero",{"reasoning":{"enabled":False}})
cases={c["id"]:c["question"] for f in ("question-plan-cases.json","fusion-holdout-cases.json") for c in json.loads((root/f).read_text())}
assert len(cases)==6
def gate_preflight(name):
    if name!="nemotron":return preflight(name)
    base,model,key,upstream,fund,extra=routes[name];rc,http,d=request(base+"/models",None)
    assert rc==0 and http==200,"catalog unavailable"
    m=next((x for x in d.get("data",[]) if x["id"]==model),None);assert m,"exact free model absent"
    assert float(m["pricing"]["prompt"])==float(m["pricing"]["completion"])==0 and "reasoning" in m["supported_parameters"],"pricing/control not verified"
    return {"model":model,"funding":"zero","pricing":m["pricing"],"at":now()}
def one(name,slot):
    question=cases[slot];base,model,key,upstream,fund,extra=routes[name];text=plan_prompt(question)
    f=out/(name+"--"+slot+".json")
    with f.with_suffix(".started").open("x") as marker:marker.write(now())
    r={"route":name,"case":slot,"requested_model":model,"funding":fund,"question":question,"prompt_sha256":sha(text.encode()),"prompt_bytes":len(text.encode()),"started_at":now(),"config":extra}
    t=time.monotonic()
    try:
        r["preflight"]=gate_preflight(name)
        body={"model":model,"messages":[{"role":"user","content":text}],"stream":False,"max_tokens":800,**extra}
        if base==V:body["providerOptions"]={"gateway":{"only":[upstream]}}
        r["request_sha256"]=sha(json.dumps(body,sort_keys=True).encode())
        rc,http,d=request(base+"/chat/completions",key,body,65)
        c=(d.get("choices") or [{}])[0];u=d.get("usage") or {};answer=c.get("message",{}).get("content")
        r.update({"curl_rc":rc,"http":http,"returned_model":d.get("model"),"finish_reason":c.get("finish_reason"),"usage":u,"answer":answer})
        if isinstance(d.get("error"),dict):r["error_message"]=re.sub(r"(?i)(bearer\s+|api[-_ ]?key[=: ]+)[A-Za-z0-9._-]+",r"\1[redacted]",str(d["error"].get("message","")))[:300]
        r["status"]="complete" if rc==0 and http==200 and r["returned_model"]==model and r["finish_reason"]=="stop" and isinstance(answer,str) and answer.strip() else "timeout" if rc==28 else "incomplete"
        if name=="nemotron" and float(u.get("cost") or 0)>0:r["status"]="unexpected_nonzero_cost"
        if r["status"]=="complete":
            obj,framing=parse(answer);r["raw_object"]=obj;r["framing"]=framing;r["plan"]=admit(obj)
    except Exception as e:r["status"]="preflight_failed";r["error"]=type(e).__name__+":"+str(e)[:160]
    r["seconds"]=time.monotonic()-t;r["ended_at"]=now()
    f.write_text(json.dumps(r,ensure_ascii=False,indent=2))
    print(json.dumps({k:r.get(k) for k in ("route","case","status","http","finish_reason","plan","usage","seconds","error_message","error")}),flush=True)
    return r
def track(name):
    for slot in sorted(cases):
        r=one(name,slot)
        if r["status"] in ("timeout","preflight_failed","unexpected_nonzero_cost") or r.get("http") in (402,429,503):break
        if routes[name][0]==V:time.sleep(12.5)
        else:time.sleep(1)
with cf.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(track,["nemotron","ministral3"]))
