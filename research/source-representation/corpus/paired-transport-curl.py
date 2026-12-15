#!/usr/bin/env python3
"""Controller-only source-packet transport to the approved Grove plan. No target code execution."""
import concurrent.futures, datetime, hashlib, json, os, pathlib, subprocess, sys, time, urllib.request, urllib.error, zipfile
P=pathlib.Path
root=P(sys.argv[1]);archive=root/"paired.zip"
model="mimo-v2.6-flash";effort="none";base="https://api.pgsgrove.com/v1"
token=os.environ["PHOENIX_GROVE_API_KEY"]
def sha(b):return hashlib.sha256(b).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def req(path,body=None):
    args=["curl","--silent","--show-error","--connect-timeout","20","--variable","%PHOENIX_GROVE_API_KEY","--expand-header","Authorization: Bearer {{PHOENIX_GROVE_API_KEY}}","-H","Content-Type: application/json","-H","Accept: application/json","--write-out","\n%{http_code}",base+path]
    payload=None
    if body is not None:
        args.extend(["--data-binary","@-"])
        payload=json.dumps(body).encode()
    p=subprocess.run(args,input=payload,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if p.returncode:raise RuntimeError("curl transport error "+str(p.returncode))
    raw,status=p.stdout.rsplit(b"\n",1);status=int(status)
    if status!=200:return status,{}
    return status,json.loads(raw)
def preflight():
    status,cat=req("/models")
    assert status==200 and any(m["id"]==model for m in cat.get("data",[])),"model missing"
    status,usage=req("/usage")
    assert status==200,"usage unavailable"
    meter=usage.get("meter")
    if isinstance(meter,dict) and isinstance(meter.get("week"),dict):
        week=meter["week"];remaining=week["percent_left"];reset=week["resets_at"]
        assert not meter.get("walled",False),"plan walled"
    else:
        remaining=100-usage["weekly_used_percent"];reset=usage["weekly_resets_at"]
    assert 0<remaining<=100 and datetime.datetime.fromisoformat(reset.replace("Z","+00:00"))>datetime.datetime.now(datetime.timezone.utc),"plan allowance unavailable"
    # No fallback or paid credit routes. Plan key endpoint refuses exhausted usage.
    return {"time":now(),"model":model,"effort":effort,"catalog_match":True,"provider_documentation":"https://api.pgsgrove.com/docs/reasoning/","funding":"existing Phoenix Grove plan allowance, no fallback","weekly_remaining_positive":True,"reset_future":True}
assert sha(archive.read_bytes())=="08dbb00e15541067706d5d1b18d57a44345f3fb9f780a4075ca4386813f7d203"
with zipfile.ZipFile(archive) as z:
    manifest=json.loads(z.read("dispatch-manifest.json"))
    packets={m["slot"]:z.read(m["slot"]+".txt") for m in manifest}
assert len(manifest)==21 and len(packets)==21
for m in manifest:assert sha(packets[m["slot"]])==m["sha256"]
out=root/"results";out.mkdir(exist_ok=True)
def run(m):
    slot=m["slot"];path=out/(slot+".json")
    # Exclusive per-slot admission journal prevents duplicate inference.
    claim=out/(slot+".started")
    try:
        with claim.open("x") as f:f.write(now()+"\n")
    except FileExistsError:return {"slot":slot,"status":"existing_no_replay"}
    start=time.monotonic();r={"slot":slot,"input_sha256":m["sha256"],"input_bytes":m["bytes"],"model_requested":model,"effort_requested":effort,"started_at":now()}
    try:
        r["preflight"]=preflight()
        body={"model":model,"reasoning_effort":effort,"messages":[{"role":"user","content":packets[slot].decode()}],"stream":False}
        assert len(body["messages"])==1 and sha(body["messages"][0]["content"].encode())==m["sha256"]
        r["request_sha256"]=sha(json.dumps(body,sort_keys=True,separators=(",",":")).encode())
        status,data=req("/chat/completions",body);r["http_status"]=status
        r["returned_model"]=data.get("model");r["response_id"]=data.get("id")
        choices=data.get("choices",[]);choice=choices[0] if choices else {}
        r["finish_reason"]=choice.get("finish_reason");r["answer"]=choice.get("message",{}).get("content")
        r["usage"]=data.get("usage")
        r["status"]="complete" if status==200 and r["returned_model"]==model and r["finish_reason"]=="stop" and isinstance(r["answer"],str) and r["answer"].strip() else "incomplete"
    except Exception as e:
        r["status"]="unknown_or_rejected";r["error_class"]=type(e).__name__;r["admission_error"]=str(e) if isinstance(e,AssertionError) else None
    r["seconds"]=time.monotonic()-start;r["ended_at"]=now()
    path.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:r.get(k) for k in ("slot","status","http_status","returned_model","finish_reason","seconds","usage")}),flush=True)
    return r
# Seven triplets, three simultaneous requests at most; each triplet is a complete
# comparison unit, and a non-complete result stops further dispatch.
for i in range(0,len(manifest),3):
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:rs=list(e.map(run,manifest[i:i+3]))
    if any(x.get("status")!="complete" for x in rs):
        print("STOP: incomplete comparison; no automatic replay",flush=True);sys.exit(2)
print("All 21 completed",flush=True)
