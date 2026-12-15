#!/usr/bin/env python3
"""Paired natural-budget sufficiency benchmark. Gold checks are evaluation only."""
import concurrent.futures as cf,json,pathlib,sys,time,zipfile,hashlib,os
from decision_gate import prompt,evaluate
from discovery_session import parse
from fusion import hits,encode
P=pathlib.Path;root=P(sys.argv[1])
s=(root/"transport.py").read_text();a=s.index('archive=root/');b=s.index('W="',a);s=s[:a]+s[b:];s=s[:s.index('def run(name,slot):')]
exec(compile(s,"transport.py","exec"))
out=root/"decisions";out.mkdir(exist_ok=True)
K="https://ai-gateway.kilo.ai/api/v1"
routes["nemotron"]=(K,"nvidia/nemotron-3.5-lightning:free",None,None,"zero",{"reasoning":{"enabled":False}})
cases={}
for row in (root/"artifacts.tsv").read_text().splitlines():
    _,h,name=row.split("\t");f=root/(name+".zip");assert sha(f.read_bytes())==h.removeprefix("sha256:")
    with zipfile.ZipFile(f) as z:
        report=json.loads(z.read("result.json"));case=report["case"]
        for b in (8192,16384):
            packet=json.loads(z.read(f"packet-{b}.json"))
            checks=report["checks"];actual=hits(packet,checks)
            assert actual==next(x.get("fused_hits",x.get("hits")) for x in report["budgets"] if x["budget"]==b)
            cases[f"{case}--{b}"]=(packet,len(actual),len(checks))
assert len(cases)==12
def gate_preflight(name):
    if name!="nemotron":return preflight(name)
    base,model,key,upstream,fund,extra=routes[name];rc,http,d=request(base+"/models",None)
    assert rc==0 and http==200,"catalog unavailable"
    m=next((x for x in d.get("data",[]) if x["id"]==model),None);assert m,"exact free model absent"
    assert float(m["pricing"]["prompt"])==float(m["pricing"]["completion"])==0 and "reasoning" in m["supported_parameters"],"free model pricing/control not verified"
    return {"model":model,"funding":"zero","pricing":m["pricing"],"at":now()}
def run_gate(name,slot):
    packet,n,total=cases[slot];base,model,key,upstream,fund,extra=routes[name];text=prompt(packet)
    f=out/(name+"--"+slot+".json")
    with f.with_suffix(".started").open("x") as marker:marker.write(now())
    r={"route":name,"slot":slot,"requested_model":model,"funding":fund,"packet_sha256":sha(encode(packet)),"prompt_sha256":sha(text.encode()),"prompt_bytes":len(text.encode()),"started_at":now(),"config":extra}
    t=time.monotonic()
    try:
        r["preflight"]=gate_preflight(name)
        body={"model":model,"messages":[{"role":"user","content":text}],"stream":False,"max_tokens":1200,**extra}
        if base==V:body["providerOptions"]={"gateway":{"only":[upstream]}}
        r["request_sha256"]=sha(json.dumps(body,sort_keys=True).encode())
        rc,http,d=request(base+"/chat/completions",key,body,65)
        c=(d.get("choices") or [{}])[0];u=d.get("usage") or {};answer=c.get("message",{}).get("content")
        r.update({"curl_rc":rc,"http":http,"returned_model":d.get("model"),"finish_reason":c.get("finish_reason"),"usage":u,"answer":answer})
        if isinstance(d.get("error"),dict):r["error_message"]=re.sub(r"(?i)(bearer\s+|api[-_ ]?key[=: ]+)[A-Za-z0-9._-]+",r"\1[redacted]",str(d["error"].get("message","")))[:300]
        r["status"]="complete" if rc==0 and http==200 and r["returned_model"]==model and r["finish_reason"]=="stop" and isinstance(answer,str) and answer.strip() else "timeout" if rc==28 else "incomplete"
        if name=="nemotron" and float(u.get("cost") or 0)>0:r["status"]="unexpected_nonzero_cost"
        if r["status"]=="complete":
            obj,framing=parse(answer);r["raw_object"]=obj;r["framing"]=framing;r["decision"]=evaluate(obj,packet)
    except Exception as e:r["status"]="preflight_failed";r["error"]=type(e).__name__+":"+str(e)[:160]
    r["seconds"]=time.monotonic()-t;r["ended_at"]=now()
    # Oracle used only after decision.
    r["coverage"]={"hits":n,"checks":total,"target":"stop" if n==total else "search"}
    f.write_text(json.dumps(r,ensure_ascii=False,indent=2))
    print(json.dumps({k:r.get(k) for k in ("route","slot","status","http","finish_reason","decision","coverage","usage","seconds","error_message","error")}),flush=True)
    return r
def track(name):
    order=sorted(cases,key=lambda k:(k.split("--")[0],k.split("--")[1]))
    # Alternate which natural budget goes first between questions.
    order=[x for i in range(0,len(order),2) for x in (order[i:i+2][::-1] if i%4 else order[i:i+2])]
    for slot in order:
        r=run_gate(name,slot)
        if r["status"] in ("timeout","preflight_failed","unexpected_nonzero_cost") or r.get("http") in (402,429,503):break
        if routes[name][0]==V:time.sleep(12.5)
        else:time.sleep(1)
with cf.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(track,["nemotron","ministral3"]))
