#!/usr/bin/env python3
"""Matched fixed 16/32 KiB versus 16 KiB + one bounded discovery round."""
import concurrent.futures as cf,copy,json,pathlib,re,sys,time,zipfile
from discovery_session import DiscoverySession,render,parse,assess
from fusion import encode,hits
P=pathlib.Path;root=P(sys.argv[1])
s=(root/"transport.py").read_text();a=s.index('archive=root/');b=s.index('W="',a);s=s[:a]+s[b:];s=s[:s.index('def run(name,slot):')]
exec(compile(s,"transport.py","exec"))
out=root/"responses";out.mkdir(exist_ok=True)
cases={}
for row in (root/"artifacts.tsv").read_text().splitlines():
    _,h,name=row.split("\t");f=root/(name+".zip");assert sha(f.read_bytes())==h.removeprefix("sha256:")
    with zipfile.ZipFile(f) as z:
        cases[name.removeprefix("fusion-holdout-")]=({b:json.loads(z.read(f"packet-{b}.json")) for b in (16384,32768)},json.loads(z.read("source-store.json")),json.loads(z.read("result.json"))["checks"])
assert len(cases)==3
def infer(name,slot,session,allow_search,turn):
    base,model,key,upstream,fund,extra=routes[name];text=render(session,allow_search)
    start=time.monotonic();r={"route":name,"model":model,"slot":slot,"turn":turn,"started_at":now(),"packet_sha256":sha(encode(session.packet)),"prompt_sha256":sha(text.encode()),"packet_bytes":len(encode(session.packet)),"prompt_bytes":len(text.encode()),"funding":fund,"config":extra}
    f=out/(name+"--"+slot+"--"+str(turn)+".json")
    with f.with_suffix(".started").open("x") as marker:marker.write(now())
    try:
        r["preflight"]=preflight(name)
        cap=4000 if name=="ministral3" else 8000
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
            obj,framing=parse(answer);r["raw_object"]=obj;r["framing"]=framing;r["validation"]=assess(obj,session,allow_search)
    except Exception as ex:r["status"]="preflight_failed";r["error"]=type(ex).__name__+":"+str(ex)[:150]
    r["seconds"]=time.monotonic()-start;r["ended_at"]=now()
    f.write_text(json.dumps(r,ensure_ascii=False,indent=2));return r
def track(name):
    arms=("adaptive16","static16","static32")
    for i,case in enumerate(("retrieval-flow","guardrail-registry","tokenizer-special")):
        for arm in arms[i:]+arms[:i]:
            packets,store,checks=cases[case];adaptive=arm=="adaptive16";slot=case+"--"+arm
            session=DiscoverySession(packets[32768 if arm=="static32" else 16384],store)
            summary={"route":name,"case":case,"arm":arm,"initial_packet":copy.deepcopy(session.packet),"turns":[],"events":[]}
            for turn in range(2 if adaptive else 1):
                r=infer(name,slot,session,adaptive and turn==0,turn)
                v=r.get("validation",{});by={}
                # Count only actually verified citations; not claim correctness.
                for c in v.get("normalized",[]):
                    for x in c["citations"]:by.setdefault(x["path"],[]).append({"text":x["quote"]})
                ch=hits({"source":[{"path":p,"spans":s} for p,s in by.items()]},checks)
                summary["turns"].append({**{k:r.get(k) for k in ("turn","status","usage","seconds","http","finish_reason","packet_sha256","prompt_sha256")},"validation":{k:v.get(k) for k in ("valid","errors","claims","citations","valid_citations","search_valid")},"packet_hits":hits(session.packet,checks),"cited_hits":ch})
                print(json.dumps({"route":name,"slot":slot,"turn":turn,"status":r["status"],"validation":summary["turns"][-1]["validation"],"packet_hits":summary["turns"][-1]["packet_hits"],"cited_hits":ch,"seconds":r["seconds"],"usage":r.get("usage")}),flush=True)
                if routes[name][0]==V:time.sleep(12.5)
                if r["status"]!="complete" or not adaptive or turn==1 or not v.get("queries"):break
                t=time.monotonic();events=session.search(v["queries"]);summary["events"]+=events;summary["search_seconds"]=time.monotonic()-t
                if not any(x["results"] for x in events):summary["no_new_evidence"]=True;break
            summary["final_packet"]=session.packet;summary["checks"]=len(checks)
            (out/(name+"--"+slot+"--summary.json")).write_text(json.dumps(summary,ensure_ascii=False,indent=2))
            if r["status"]!="complete":return
with cf.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(track,["ministral3","inklingmini"]))
