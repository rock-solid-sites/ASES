#!/usr/bin/env python3
import concurrent.futures as cf,datetime,hashlib,json,pathlib,subprocess,sys,time,zipfile
P=pathlib.Path;root=P(sys.argv[1]);archive=root/"paired.zip";out=root/"results";out.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(archive.read_bytes())=="08dbb00e15541067706d5d1b18d57a44345f3fb9f780a4075ca4386813f7d203"
with zipfile.ZipFile(archive) as z:
    rows=json.loads(z.read("dispatch-manifest.json"))
    packets={m["slot"]:z.read(m["slot"]+".txt") for m in rows}
for m in rows:assert sha(packets[m["slot"]])==m["sha256"]
routes={
 "nemotron":("https://ai-gateway.kilo.ai/api/v1","nvidia/nemotron-3.5-lightning:free",{"reasoning":{"enabled":False}},"free anonymous; current zero prices"),
 "mistral":("https://oai.endpoints.kepler.ai.cloud.ovh.net/v1","Mistral-Small-3.2-24B-Instruct-2506",{},"anonymous evaluation; non-reasoning instruction model"),
 "llama":("https://oai.endpoints.kepler.ai.cloud.ovh.net/v1","Meta-Llama-3_3-70B-Instruct",{},"anonymous evaluation; non-reasoning instruction model")}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def request(url,body=None,limit=20):
    args=["curl","-q","--silent","--show-error","--connect-timeout","10","--max-time",str(limit),"-H","Content-Type: application/json","--write-out","\n%{http_code}",url]
    p=subprocess.run(args+([] if body is None else ["--data-binary","@-"]),input=None if body is None else json.dumps(body).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:raw,status=p.stdout.rsplit(b"\n",1);status=int(status)
    except ValueError:raw=p.stdout;status=0
    try:data=json.loads(raw)
    except ValueError:data={}
    return p.returncode,status,data
def run(name,slot):
    base,model,extra,funding=routes[name];path=out/(name+"--"+slot+".json")
    with (out/(name+"--"+slot+".started")).open("x") as f:f.write(now())
    start=time.monotonic();rec={"route":name,"requested_model":model,"slot":slot,"funding":funding,"input_sha256":sha(packets[slot]),"input_bytes":len(packets[slot]),"configuration":extra,"started_at":now()}
    try:
        rc,http,cat=request(base+"/models")
        assert rc==0 and http==200,"catalog unavailable"
        match=next((m for m in cat.get("data",[]) if m["id"]==model),None);assert match,"missing exact model"
        if name=="nemotron":
            assert model.endswith(":free") and float(match["pricing"]["prompt"])==float(match["pricing"]["completion"])==0 and "reasoning" in match["supported_parameters"]
        rec["preflight"]={"catalog_match":True,"catalog_price":match.get("pricing"),"at":now()}
        body={"model":model,"messages":[{"role":"user","content":packets[slot].decode()}],"stream":False,**extra}
        rec["request_sha256"]=sha(json.dumps(body,sort_keys=True).encode())
        rc,http,data=request(base+"/chat/completions",body,90)
        rec.update({"curl_rc":rc,"http":http,"returned_model":data.get("model"),"usage":data.get("usage"),"provider":data.get("provider")})
        c=(data.get("choices") or [{}])[0];rec["finish_reason"]=c.get("finish_reason");rec["answer"]=c.get("message",{}).get("content")
        rec["error_code"]=data.get("error",{}).get("code") if isinstance(data.get("error"),dict) else None
        rec["status"]="complete" if rc==0 and http==200 and rec["returned_model"]==model and rec["finish_reason"]=="stop" and isinstance(rec["answer"],str) and rec["answer"].strip() else "timeout" if rc==28 else "incomplete"
    except Exception as e:rec["status"]="preflight_failed";rec["error"]=type(e).__name__+":"+str(e)
    rec["seconds"]=time.monotonic()-start;rec["ended_at"]=now();path.write_text(json.dumps(rec,indent=2,ensure_ascii=False))
    print(json.dumps({k:rec.get(k) for k in ("route","slot","status","http","returned_model","finish_reason","seconds","usage")}),flush=True)
    return rec
# A true timeout terminates the local HTTP request, not a claim that upstream compute stopped.
# The operator authorized provider replacement on timeout; no automatic replay or paid route.
def track(name):
    selected=["swarm-handoff-A","swarm-handoff-B","swarm-handoff-C"]
    if name=="nemotron":selected+=["mcp-extension-manifest-A","mcp-extension-manifest-B","mcp-extension-manifest-C"]
    if name!="nemotron":
        t=time.monotonic()
        with cf.ThreadPoolExecutor(max_workers=2) as pool:res=list(pool.map(lambda s:run(name,s),selected[:2]))
        if any(x["status"]=="timeout" or x.get("http") in (402,429) for x in res):return
        time.sleep(max(0,61-(time.monotonic()-t)))
        run(name,selected[2])
    else:
        for i in range(0,len(selected),3):
            with cf.ThreadPoolExecutor(max_workers=3) as pool:res=list(pool.map(lambda s:run(name,s),selected[i:i+3]))
            if any(x["status"]=="timeout" or x.get("http") in (402,429) for x in res):return
with cf.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(track,routes))
