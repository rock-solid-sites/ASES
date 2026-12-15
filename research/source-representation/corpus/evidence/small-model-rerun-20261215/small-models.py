#!/usr/bin/env python3
"""Small model paired public-source benchmark. Exact identities and no model fallback."""
import concurrent.futures as cf,datetime,hashlib,json,pathlib,subprocess,sys,time,zipfile,os,re
P=pathlib.Path;root=P(sys.argv[1]);out=root/"results";out.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
archive=root/"paired.zip"
assert sha(archive.read_bytes())=="08dbb00e15541067706d5d1b18d57a44345f3fb9f780a4075ca4386813f7d203"
packets={}
with zipfile.ZipFile(archive) as z:
    for r in json.loads(z.read("dispatch-manifest.json")):
        if r["slot"].startswith(("swarm-handoff","mcp-extension-manifest")):
            b=z.read(r["slot"]+".txt");assert sha(b)==r["sha256"];packets[r["slot"]]=b
assert len(packets)==6
V="https://ai-gateway.vercel.sh/v1";G="https://api.groq.com/openai/v1";N="https://integrate.api.nvidia.com/v1"
routes={
"flint":(V,"recursive/flint-v1.1","VERCEL_AI_GATEWAY_API_KEY","recursive","zero",{"reasoning":{"effort":"low"}}),
"beam":(V,"reflection/beam-contributor","VERCEL_AI_GATEWAY_API_KEY","reflection","zero",{"reasoning":{"effort":"low"}}),
"ministral3":(V,"mistral/ministral-3b","VERCEL_AI_GATEWAY_API_KEY","mistral","promo",{}),
"inklingmini":(V,"thinkingmachines/inkling-2-mini","VERCEL_AI_GATEWAY_API_KEY","boundless","promo",{"reasoning":{"effort":"low"}}),
"gemma4b":(N,"google/gemma-3-4b-it","NVIDIA_NIM_API_KEY",None,"developer_free",{}),
"gemma12b":(N,"google/gemma-3-12b-it","NVIDIA_NIM_API_KEY",None,"developer_free",{}),
"oss20b":(G,"openai/gpt-oss-20b","GROQ_API_KEY",None,"historically_verified_free",{"reasoning_effort":"low"}),
"qwen27b":(G,"qwen/qwen3.8-27b","GROQ_API_KEY",None,"historically_verified_free",{"reasoning_effort":"none"})
}
def request(url,key,body=None,timeout=20):
    args=["curl","-q","--silent","--show-error","--connect-timeout","10","--max-time",str(timeout),"-H","Content-Type: application/json","--write-out","\n%{http_code}"]
    if key:args+=["--variable","%"+key,"--expand-header","Authorization: Bearer {{"+key+"}}"]
    args+=[url]
    if body is not None:args+=["--data-binary","@-"]
    p=subprocess.run(args,input=None if body is None else json.dumps(body).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:raw,http=p.stdout.rsplit(b"\n",1);http=int(http)
    except ValueError:raw=p.stdout;http=0
    try:d=json.loads(raw)
    except ValueError:d={}
    return p.returncode,http,d
def preflight(name):
    base,model,key,upstream,fund,extra=routes[name]
    rc,http,d=request(base+"/models",key)
    assert rc==0 and http==200,"catalog unavailable"
    m=next((x for x in d.get("data",[]) if x["id"]==model),None);assert m,"exact model absent"
    obs={"at":now(),"model":model,"funding":fund}
    if base==V:
        rc,http,d=request(base+"/models/"+model+"/endpoints",None);assert rc==0 and http==200,"endpoint lookup failed"
        m=d["data"];ep=next(x for x in m["endpoints"] if x["provider_name"]==upstream)
        prices=ep["pricing"];p=float(prices["prompt"]);c=float(prices["completion"])
        assert p>=0 and c>=0
        if "reasoning" in extra:assert extra["reasoning"]["effort"] in m["reasoning"]["supported_efforts"]
        if fund=="zero":assert p==c==0 and float(prices.get("internal_reasoning",0))==0
        else:assert p<=0.0000001 and c<=0.0000003 and float(prices.get("internal_reasoning",0))==0
        rc,http,d=request(base+"/credits",key);assert rc==0 and http==200,"credit read failed"
        balance=float(d["balance"]);used=float(d["total_used"])
        assert abs(balance+used-5)<0.001 and balance>4,"expected existing promotional pool not verified"
        obs.update({"provider":upstream,"pricing":prices,"credit_balance":balance,"total_used":used})
    return obs
def run(name,slot):
    base,model,key,upstream,fund,extra=routes[name]
    start=time.monotonic();r={"route":name,"requested_model":model,"slot":slot,"input_sha256":sha(packets[slot]),"input_bytes":len(packets[slot]),"started_at":now(),"funding":fund,"config":extra,"endpoint":base}
    with (out/(name+"--"+slot+".started")).open("x") as f:f.write(now())
    try:
        r["preflight"]=preflight(name)
        body={"model":model,"messages":[{"role":"user","content":packets[slot].decode()}],"stream":False,"max_tokens":2000,**extra}
        if base==V:body["providerOptions"]={"gateway":{"only":[upstream]}}
        r["request_sha256"]=sha(json.dumps(body,sort_keys=True).encode())
        rc,http,d=request(base+"/chat/completions",key,body,90)
        c=(d.get("choices") or [{}])[0];usage=d.get("usage") or {}
        r.update({"curl_rc":rc,"http":http,"returned_model":d.get("model"),"usage":usage,"finish_reason":c.get("finish_reason"),"answer":c.get("message",{}).get("content")})
        er=d.get("error")
        if isinstance(er,dict):
            r["error_code"]=er.get("code");r["error_type"]=er.get("type")
            msg=str(er.get("message",""))
            # Retain limited diagnostic categories, never raw headers or credentials.
            r["error_message"]=re.sub(r"(?i)(bearer\s+|api[-_ ]?key[=: ]+)[A-Za-z0-9._-]+",r"\1[redacted]",msg)[:400]
        r["status"]="complete" if rc==0 and http==200 and r["returned_model"]==model and r["finish_reason"]=="stop" and isinstance(r["answer"],str) and r["answer"].strip() else "timeout" if rc==28 else "incomplete"
    except Exception as e:r["status"]="preflight_failed";r["error"]=type(e).__name__+":"+str(e)[:150]
    r["seconds"]=time.monotonic()-start;r["ended_at"]=now()
    (out/(name+"--"+slot+".json")).write_text(json.dumps(r,ensure_ascii=False,indent=2))
    print(json.dumps({k:r.get(k) for k in ("route","slot","status","http","returned_model","seconds","finish_reason","error_code","error_message","usage")}),flush=True)
    return r
def track(name):
    # Manifest first: small matched triplet; then Swarm. Counterbalance original frozen slots.
    slots=[f"{case}-{letter}" for case in ("mcp-extension-manifest","swarm-handoff") for letter in "ABC"]
    for i,s in enumerate(slots):
        r=run(name,s)
        if r["status"] not in ("complete",):
            # Stop on contract rejection, timeout, quota, wrong model or incomplete output.
            return
        if routes[name][0]==G and i in (1,3,4):
            # Published 8k TPM; do not pile large packets into same window.
            time.sleep(61)
with cf.ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(track,routes))
