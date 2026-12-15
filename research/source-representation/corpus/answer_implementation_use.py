#!/usr/bin/env python3
"""Frozen matched one-turn public-source answering experiment; exact free models.
All prompt bytes, outputs, usage and failures retained. No target execution."""
import concurrent.futures as cf,datetime,hashlib,json,pathlib,re,subprocess,sys,time,zipfile
P=pathlib.Path;root=P(sys.argv[1]);out=root/"answers";out.mkdir(exist_ok=False)
BASE="https://ai-gateway.kilo.ai/api/v1"
MODELS={"nemotron":"nvidia/nemotron-3.5-lightning:free","glm":"z-ai/glm-5.3:free"}
CASES=["mcp-jwt","chatkit-custom-actions","realtime-codec"]
ARMS=["fusion-v3-16384","focused-8192","focused-16384","use-bridge-16384","known-files"]
SUFFIX=('\n\nRespond in JSON only, with keys "claims" and "unknown". Each claim must be a short factual statement (at most 40 words) and cite one or more supplied source spans. '
'Use {"claims":[{"text":"...","refs":[{"path":"exact path","start":1,"end":2}]}],"unknown":["missing evidence"]}. '
'Use at most 7 claims and 3 unknowns; cover all parts of the question. Do not invent code, behavior or citations. References must be contiguous supplied lines; keep references as short as possible. No Markdown fence or extra text.')
def sha(b):return hashlib.sha256(b).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def req(url,body=None,timeout=60):
    cmd=["curl","-q","-sS","--connect-timeout","10","--max-time",str(timeout),"-H","Content-Type: application/json","--write-out","\n%{http_code}",url]
    if body is not None:cmd+=["--data-binary","@-"]
    r=subprocess.run(cmd,input=None if body is None else json.dumps(body).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:raw,http=r.stdout.rsplit(b"\n",1);http=int(http);d=json.loads(raw)
    except (ValueError,UnicodeError):http=0;d={}
    return r.returncode,http,d
def catalog():
    rc,http,d=req(BASE+"/models",timeout=15);assert rc==0 and http==200,"model catalog unavailable"
    result={}
    for name,model in MODELS.items():
        row=next(x for x in d["data"] if x["id"]==model)
        assert float(row["pricing"]["prompt"])==float(row["pricing"]["completion"])==0,"nonzero price"
        for key,value in row["pricing"].items():
            if key in ("internal_reasoning","reasoning","input_cache_read","input_cache_write","request"):assert float(value)==0,"extra price"
        assert "reasoning" in row.get("supported_parameters",[]),"unqualified reasoning config"
        result[name]={"at":now(),"id":model,"pricing":row["pricing"],"context_length":row["context_length"]}
    return result
slots={}
manifest={name:h.removeprefix("sha256:") for _,h,name in (l.split("\t") for l in (root/"artifacts.tsv").read_text().splitlines())}
for case in CASES:
    path=root/("use-"+case+".zip");assert sha(path.read_bytes())==manifest["use-"+case]
    with zipfile.ZipFile(path) as z:
        for arm in ARMS:
            raw=z.read(arm+".txt")+SUFFIX.encode();p=json.loads(z.read(arm+".json"))
            slots[(case,arm)]=(raw,p)
meta=catalog()
(out/"preflight.json").write_text(json.dumps({"models":meta,"cases":CASES,"arms":ARMS,"suffix":SUFFIX,"config":{"reasoning":{"enabled":False},"max_tokens":1800,"temperature":0,"stream":False},"at":now()},indent=2))
def run(t):
    name,case,arm=t;model=MODELS[name];prompt,packet=slots[(case,arm)]
    key=name+"--"+case+"--"+arm;path=out/(key+".json")
    (out/(key+".started")).write_text(now())
    started=time.monotonic()
    r={"model_route":name,"requested_model":model,"case":case,"arm":arm,"input_bytes":len(prompt),"prompt_sha256":sha(prompt),"started":now()}
    try:
        # Recheck exact zero-price route before each call. No auto/free router,
        # no fallback to another provider/model, no credential or spend.
        pre=catalog()[name];r["preflight"]=pre
        body={"model":model,"messages":[{"role":"user","content":prompt.decode()}],"stream":False,"max_tokens":1800,"temperature":0,"reasoning":{"enabled":False}}
        r["request_sha256"]=sha(json.dumps(body,sort_keys=True).encode())
        rc,http,d=req(BASE+"/chat/completions",body,60)
        ch=(d.get("choices") or [{}])[0];msg=ch.get("message") or {};answer=msg.get("content")
        r.update({"curl_rc":rc,"http":http,"returned_model":d.get("model"),"usage":d.get("usage"),"finish_reason":ch.get("finish_reason"),"answer":answer,"response_id":d.get("id")})
        if isinstance(d.get("error"),dict):r["error"]={k:str(d["error"].get(k,""))[:250] for k in ("code","type","message")}
        r["status"]="complete" if rc==0 and http==200 and d.get("model")==model and ch.get("finish_reason")=="stop" and isinstance(answer,str) and answer.strip() else "incomplete"
        if r["status"]=="complete":
            try:o=json.loads(answer)
            except (ValueError,TypeError):o=None
            refs=[];valid=0;malformed=0
            if isinstance(o,dict) and isinstance(o.get("claims"),list) and isinstance(o.get("unknown"),list):
                for cl in o["claims"]:
                    if not isinstance(cl,dict) or not isinstance(cl.get("text"),str) or not isinstance(cl.get("refs"),list) or not cl["refs"]:malformed+=1;continue
                    for ref in cl["refs"]:
                        if not isinstance(ref,dict):malformed+=1;continue
                        p,a,b=ref.get("path"),ref.get("start"),ref.get("end")
                        ok=type(a) is int and type(b) is int and 1<=a<=b and any(rec["path"]==p and any(s["start"]<=a<=b<=s["end"] for s in rec["spans"]) for rec in packet["source"])
                        refs.append({"path":p,"start":a,"end":b,"valid":bool(ok)});valid+=bool(ok)
                r["parsed"]=o;r["citation_check"]={"valid":valid,"total":len(refs),"malformed_claims_or_refs":malformed,"refs":refs,"all_valid":bool(refs) and valid==len(refs) and not malformed}
            else:r["citation_check"]={"parse_error":True,"all_valid":False}
    except Exception as e:r.update({"status":"preflight_or_transport_error","error":type(e).__name__+":"+str(e)[:200]})
    r["seconds"]=round(time.monotonic()-started,3);r["ended"]=now();path.write_text(json.dumps(r,ensure_ascii=False,indent=2))
    print(json.dumps({k:r.get(k) for k in ("model_route","case","arm","status","http","returned_model","finish_reason","usage","seconds","error")}),flush=True)
    return r
# Rotate arm order by case and model. Each arm is one independent context.
tasks=[]
for i,case in enumerate(CASES):
    for j,name in enumerate(MODELS):
        n=(i+j*2)%len(ARMS)
        for arm in ARMS[n:]+ARMS[:n]:tasks.append((name,case,arm))
with cf.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(run,tasks))
