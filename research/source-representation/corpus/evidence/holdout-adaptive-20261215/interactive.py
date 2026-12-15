#!/usr/bin/env python3
"""Matched static and adaptive source-only trials. Provider APIs only; no target execution."""
import concurrent.futures as cf,copy,json,pathlib,re,sys,time,zipfile
from evidence_session import EvidenceSession,prompt,validate
from fusion import encode
P=pathlib.Path;root=P(sys.argv[1]);out=root/"responses";out.mkdir(exist_ok=True)
# Reuse the previous admitted provider transport with its funding/model checks.
s=(root/"transport.py").read_text();a=s.index('archive=root/');b=s.index('W="',a)
s=s[:a]+s[b:];s=s[:s.index('def run(name,slot):')]
exec(compile(s,"transport.py","exec"))
out=root/"responses";out.mkdir(exist_ok=True)
routes["nwglm"]=(W,"glm-5.3-flash","NEURALWATT_API_KEY",None,"trial_promo",{"reasoning_effort":"low"})
cases={}
for row in (root/"artifacts.tsv").read_text().splitlines():
    _,h,name=row.split("\t");f=root/(name+".zip");assert sha(f.read_bytes())==h.removeprefix("sha256:")
    with zipfile.ZipFile(f) as z:
        cases[name.removeprefix("fusion-holdout-")]=({b:json.loads(z.read(f"packet-{b}.json")) for b in (8192,16384)},json.loads(z.read("source-store.json")))
assert len(cases)==3
def infer(name,slot,packet,adaptive,turn):
    base,model,key,upstream,fund,extra=routes[name]
    text=prompt(packet)
    if not adaptive:text=text.replace("Request at most two missing ranges, at most 40 lines each, from supplied files or omitted candidate paths.","No follow-up reads are available; use an empty requests array and describe missing evidence instead.")
    if turn==2:text=text.replace("Request at most two missing ranges, at most 40 lines each, from supplied files or omitted candidate paths.","This is the final turn. Use an empty requests array and describe any remaining missing evidence.")
    start=time.monotonic();r={"route":name,"model":model,"slot":slot,"turn":turn,"started_at":now(),"packet_sha256":sha(encode(packet)),"prompt_sha256":sha(text.encode()),"packet_bytes":len(encode(packet)),"prompt_bytes":len(text.encode()),"funding":fund,"config":extra}
    f=out/(name+"--"+slot+"--"+str(turn)+".json")
    with f.with_suffix(".started").open("x") as marker:marker.write(now())
    try:
        r["preflight"]=preflight(name)
        cap=4000 if name=="ministral3" else 8000 if name=="inklingmini" else 3000
        body={"model":model,"messages":[{"role":"user","content":text}],"stream":False,"max_tokens":cap,**extra}
        if base==V:body["providerOptions"]={"gateway":{"only":[upstream]}}
        r["request_sha256"]=sha(json.dumps(body,sort_keys=True).encode())
        rc,http,d=request(base+"/chat/completions",key,body,90)
        c=(d.get("choices") or [{}])[0];answer=c.get("message",{}).get("content")
        r.update({"curl_rc":rc,"http":http,"returned_model":d.get("model"),"usage":d.get("usage"),"finish_reason":c.get("finish_reason"),"answer":answer})
        er=d.get("error")
        if isinstance(er,dict):r["error_message"]=re.sub(r"(?i)(bearer\s+|api[-_ ]?key[=: ]+)[A-Za-z0-9._-]+",r"\1[redacted]",str(er.get("message","")))[:400]
        r["status"]="complete" if rc==0 and http==200 and r["returned_model"]==model and r["finish_reason"]=="stop" and isinstance(answer,str) and answer.strip() else "timeout" if rc==28 else "incomplete"
        if r["status"]=="complete":
            try:parsed=json.loads(answer)
            except (ValueError,TypeError):parsed=None
            r["parsed"]=parsed;r["validation"]=validate(parsed,packet)
    except Exception as ex:r["status"]="preflight_failed";r["error"]=type(ex).__name__+":"+str(ex)[:150]
    r["seconds"]=time.monotonic()-start;r["ended_at"]=now()
    f.write_text(json.dumps(r,ensure_ascii=False,indent=2));return r
def track(name):
    for i,case in enumerate(("retrieval-flow","guardrail-registry","tokenizer-special")):
        for arm in (("adaptive8","static16") if i%2==0 else ("static16","adaptive8")):
            packets,store=cases[case];adaptive=arm=="adaptive8";slot=case+"--"+arm
            session=EvidenceSession(packets[8192 if adaptive else 16384],store)
            summary={"route":name,"case":case,"arm":arm,"initial_packet":copy.deepcopy(session.packet),"turns":[],"events":[]}
            for turn in range(3 if adaptive else 1):
                r=infer(name,slot,session.packet,adaptive,turn);summary["turns"].append({k:r.get(k) for k in ("turn","status","validation","usage","seconds","http","finish_reason")})
                print(json.dumps({"route":name,"slot":slot,"turn":turn,"status":r["status"],"validation":r.get("validation"),"seconds":r["seconds"],"usage":r.get("usage")}),flush=True)
                if routes[name][0]==V:time.sleep(12.5)
                if r["status"]!="complete":break
                answer=r.get("parsed")
                if not adaptive or turn==2 or not isinstance(answer,dict) or not answer.get("requests"):break
                try:events=session.expand(answer["requests"]);summary["events"]+=events
                except ValueError as ex:summary["rejected_request"]=str(ex);break
                if not any(e["added_lines"] for e in events):summary["no_new_evidence"]=True;break
            summary["final_packet"]=session.packet
            (out/(name+"--"+slot+"--summary.json")).write_text(json.dumps(summary,ensure_ascii=False,indent=2))
            if r["status"]!="complete":return
with cf.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(track,["ministral3","inklingmini","nwglm"]))
