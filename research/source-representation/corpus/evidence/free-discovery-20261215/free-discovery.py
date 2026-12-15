#!/usr/bin/env python3
"""Paired free-model replication and discovery. Only public source packets; no tools, no paid fallback."""
import concurrent.futures as cf,datetime,hashlib,json,pathlib,subprocess,sys,time,zipfile,os
P=pathlib.Path;root=P(sys.argv[1]);out=root/"wave2";out.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def curl(url,body=None,auth=False,limit=20):
    a=["curl","-q","--silent","--show-error","--connect-timeout","10","--max-time",str(limit),"-H","Content-Type: application/json","--write-out","\n%{http_code}"]
    if auth:a+=["--variable","%OPENROUTER_API_KEY","--expand-header","Authorization: Bearer {{OPENROUTER_API_KEY}}"]
    a+=[url]
    if body is not None:a+=["--data-binary","@-"]
    p=subprocess.run(a,input=None if body is None else json.dumps(body).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:raw,http=p.stdout.rsplit(b"\n",1);http=int(http)
    except ValueError:raw=p.stdout;http=0
    try:d=json.loads(raw)
    except ValueError:d={}
    return p.returncode,http,d
archive=root/"paired.zip";assert sha(archive.read_bytes())=="08dbb00e15541067706d5d1b18d57a44345f3fb9f780a4075ca4386813f7d203"
packets={}
with zipfile.ZipFile(archive) as z:
    for r in json.loads(z.read("dispatch-manifest.json")):
        if r["slot"].startswith("swarm-handoff"):
            raw=z.read(r["slot"]+".txt");assert sha(raw)==r["sha256"];packets[r["slot"]]=raw
for row in (root/"discovery-artifacts.tsv").read_text().splitlines():
    _,digest,name=row.split("\t");a=root/(name+".zip");assert sha(a.read_bytes())==digest.removeprefix("sha256:")
    with zipfile.ZipFile(a) as z:
        for cond in ("graph","discovery"):packets[name+"--"+cond]=z.read(cond+"-prompt.txt")
routes={"liquid":("https://openrouter.ai/api/v1","liquid/lfm-3-1.7b:free",True),
        "gemma":("https://openrouter.ai/api/v1","google/gemma-4-26b-a4b-it:free",True),
        "nemotron":("https://ai-gateway.kilo.ai/api/v1","nvidia/nemotron-3.5-lightning:free",False)}
def run(name,slot):
    base,model,auth=routes[name]
    claim=out/(name+"--"+slot+".started")
    with claim.open("x") as f:f.write(now())
    start=time.monotonic()
    r={"route":name,"requested_model":model,"slot":slot,"input_sha256":sha(packets[slot]),"input_bytes":len(packets[slot]),"started_at":now(),"funding":"zero-price exact model; no paid fallback","reasoning_requested":{"enabled":False}}
    try:
        rc,http,cat=curl(base+"/models",auth=auth);assert rc==0 and http==200,"catalog unavailable"
        m=next((m for m in cat.get("data",[]) if m["id"]==model),None);assert m and model.endswith(":free"),"model missing"
        assert float(m["pricing"]["prompt"])==float(m["pricing"]["completion"])==0 and "reasoning" in m["supported_parameters"],"catalog not zero-priced or missing reasoning control"
        if auth:
            rc,http,key=curl(base+"/key",auth=True);assert rc==0 and http==200,"account metadata unavailable"
            d=key["data"];assert d["is_free_tier"] and d["free_model_daily_requests"]["remaining"]>0,"free tier exhausted"
            r["preflight_remaining_free"]=d["free_model_daily_requests"]["remaining"]
        r["preflight_at"]=now();r["catalog_price"]=m["pricing"]
        body={"model":model,"messages":[{"role":"user","content":packets[slot].decode()}],"stream":False,"reasoning":{"enabled":False}}
        if auth:body["provider"]={"allow_fallbacks":False,"require_parameters":True,"max_price":{"prompt":0,"completion":0,"request":0}}
        r["request_sha256"]=sha(json.dumps(body,sort_keys=True).encode())
        rc,http,d=curl(base+"/chat/completions",body,auth,90)
        c=(d.get("choices") or [{}])[0]
        r.update({"curl_rc":rc,"http":http,"returned_model":d.get("model"),"usage":d.get("usage"),"provider":d.get("provider"),"finish_reason":c.get("finish_reason"),"answer":c.get("message",{}).get("content"),"error_code":d.get("error",{}).get("code") if isinstance(d.get("error"),dict) else None})
        r["status"]="complete" if rc==0 and http==200 and r["returned_model"]==model and r["finish_reason"]=="stop" and isinstance(r["answer"],str) and r["answer"].strip() else "timeout" if rc==28 else "incomplete"
        cost=(r.get("usage") or {}).get("cost")
        if cost is not None and float(cost)!=0:r["status"]="unexpected_nonzero_cost"
    except Exception as e:r["status"]="preflight_failed";r["error"]=type(e).__name__+":"+str(e)
    r["seconds"]=time.monotonic()-start;r["ended_at"]=now()
    (out/(name+"--"+slot+".json")).write_text(json.dumps(r,indent=2,ensure_ascii=False))
    print(json.dumps({k:r.get(k) for k in ("route","slot","status","http","returned_model","finish_reason","seconds","usage")}),flush=True)
    return r
def track(name):
    # Start with the same cross-file case in all three families; then other cases.
    slots=[f"discovery-{case}--{cond}" for case in ("cc-import-flow","symphony-workspace-flow","swarm-tool-flow") for cond in ("graph","discovery")]
    if name!="nemotron":slots+=["swarm-handoff-A","swarm-handoff-B","swarm-handoff-C"]
    for s in slots:
        r=run(name,s)
        if r["status"] in ("timeout","preflight_failed","unexpected_nonzero_cost") or r.get("http") in (402,429,503):break
        # pace shared free account; 2 OR tracks at most 15/min at this spacing.
        if name!="nemotron":time.sleep(8)
with cf.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(track,routes))
