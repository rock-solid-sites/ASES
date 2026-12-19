"""Read-only, non-authorizing provider observations. Python standard library."""
import argparse
import concurrent.futures
import contextlib
import fcntl
import importlib
import time
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import uuid
from capacity_observation_v1 import read_codex, local_capacity

UTC = dt.timezone.utc
GH = "https://api.github.com"
GL = "https://gitlab.com/api/v4"
CF = "https://api.cloudflare.com/client/v4"

# Read-only probe adapters keyed by provider name; the bindings file key is the
# provider name. Values are (module, probe attribute), imported lazily because
# adapter modules import this module (top-level imports would be circular).
# Registering a provider here enables both full collection (collect) and
# scoped refresh (availability_query_v1.refresh_provider) without duplicating
# collection, locking, secret retrieval or snapshot persistence code.
PROBE_ADAPTERS = {
    "cloudflare": ("cloudflare_usage_v1", "cloudflare_usage_probe"),
    "phoenix-grove": ("grove_usage_v1", "grove_probe"),
    "vercel": ("gateway_balance_v1", "vercel_probe"),
    "openrouter": ("gateway_balance_v1", "openrouter_probe"),
    "mistral": ("mistral_observation_v1", "mistral_probe"),
    "deepseek": ("deepseek_observation_v1", "deepseek_probe"),
}


def load_probe(provider):
    module_name, attr = PROBE_ADAPTERS[provider]
    return getattr(importlib.import_module(module_name), attr)
def classify(code, valid):
    if code == 200: return "observed" if valid else "invalid_response"
    if code is None: return "unavailable"
    return {401:"unauthorized",403:"forbidden",404:"not_found",429:"rate_limited"}.get(code,"unavailable" if code>=500 else "http_error")

def observation(provider, account, kind, source, code, data, now=None):
    return {"provider":provider,"account":account,"kind":kind,"source":source,
            "observed_at":(now or dt.datetime.now(UTC)).isoformat(),
            "status":classify(code,data is not None),"http_status":code,
            "data":data if code==200 else None,"remaining":None,"admission_authority":False}

def fresh(row, now, ttl_seconds):
    if row["status"]!="observed": return False
    try: age=(now-dt.datetime.fromisoformat(row["observed_at"])).total_seconds()
    except (ValueError,TypeError,KeyError): return False
    return 0<=age<ttl_seconds

def pick(v, fields): return {k:v[k] for k in fields if k in v}

def github_usage(v, login):
    if not isinstance(v,dict) or v.get("user")!=login or not isinstance(v.get("timePeriod"),dict) or not isinstance(v.get("usageItems"),list): return None
    if not v["timePeriod"]: return None
    fields=("product","sku","grossQuantity","discountQuantity","netQuantity","grossAmount","discountAmount","netAmount","pricePerUnit","unitType")
    if any(not isinstance(x,dict) or not all(k in x for k in ("product","sku","unitType")) for x in v["usageItems"]): return None
    return {"timePeriod":v["timePeriod"],"usageItems":[pick(x,fields) for x in v["usageItems"]]}

def gitlab_usage(v):
    x=v.get("ci_minutes_usage") if isinstance(v,dict) else None
    if not isinstance(x,dict): return None
    out=pick(x,("total_minutes_used","monthly_minutes_used","purchased_minutes_used"))
    return out if out and all(type(a) is int and a>=0 for a in out.values()) else None

def cloudflare_entitlements(v):
    if not isinstance(v,dict) or v.get("success") is not True or not isinstance(v.get("result"),list): return None
    if any(not isinstance(x,dict) or "feature" not in x or "allocation" not in x for x in v["result"]): return None
    return [pick(x,("feature","allocation","created_date","edited_date","deleted_date")) for x in v["result"]]

def modal_usage(v):
    keys=("metered_cost","billed_cost","adjustments","metered_cost_breakdown")
    if not isinstance(v,dict) or not all(k in v for k in keys): return None
    if not all(isinstance(v[k],dict) for k in keys[2:]): return None
    if not all(isinstance(v[k],str) for k in keys[:2]): return None
    return pick(v,keys)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def get(url, token, github=False, *, body=None):
    if not token: return None,None
    # Only explicit HTTPS provider origins; no redirects with credentials.
    parsed=urllib.parse.urlsplit(url)
    if parsed.scheme!="https" or parsed.netloc not in {"api.github.com","gitlab.com","api.cloudflare.com","api.mistral.ai","console.mistral.ai","api.deepseek.com","ai-gateway.vercel.sh","openrouter.ai","api.pgsgrove.com"}: raise ValueError("unapproved origin")
    headers={"Authorization":"Bearer "+token,"User-Agent":"ASES-resource-observation-v0","Accept":"application/json"}
    if github: headers["X-GitHub-Api-Version"]="2026-03-10"
    if body is not None:
        from cloudflare_usage_v1 import URL, query_body
        if url != URL or body != query_body(dt.datetime.now(UTC).date()):
            raise ValueError("unapproved analytics query")
        headers["Content-Type"]="application/json"
    req=urllib.request.Request(url,headers=headers,method="POST" if body is not None else "GET",data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=8) as r:
            raw=r.read(2_000_001)
            return r.status,json.loads(raw) if len(raw)<=2_000_000 else None
    except urllib.error.HTTPError as e: return e.code,None
    except (urllib.error.URLError,TimeoutError,ValueError,OSError): return None,None

def github_probe(key, token):
    source=GH+"/user"
    status,v=get(source,token,True)
    identity={"id":v["id"],"login":v["login"]} if isinstance(v,dict) and type(v.get("id")) is int and isinstance(v.get("login"),str) else None
    account="github:"+str(identity["id"]) if identity else "unverified:"+key
    rows=[observation("github",account,"identity",source,status,identity)]
    if identity:
        url=GH+"/users/"+urllib.parse.quote(identity["login"],safe="")+"/settings/billing/usage/summary"
        code,data=get(url,token,True)
        rows.append(observation("github",account,"billing_summary",url,code,github_usage(data,identity["login"])))
    return rows

def gitlab_probe(token):
    url=GL+"/user"; status,v=get(url,token)
    identity=pick(v,("id","username")) if isinstance(v,dict) and type(v.get("id")) is int else None
    rows=[observation("gitlab","gitlab-user:"+str(identity["id"]) if identity else "unverified","identity",url,status,identity)]
    if not identity: return rows
    url=GL+"/namespaces?owned_only=true&per_page=100"
    status,v=get(url,token)
    items=[pick(x,("id","kind","full_path")) for x in v if isinstance(x,dict) and type(x.get("id")) is int] if isinstance(v,list) else None
    rows.append(observation("gitlab","gitlab-user:"+str(identity["id"]),"owned_namespace_page",url,status,items))
    if isinstance(v,list):
        for x in v:
            if isinstance(x,dict) and type(x.get("id")) is int:
                rows.append(observation("gitlab","gitlab-namespace:"+str(x["id"]),"ci_minutes_usage",url,status,gitlab_usage(x)))
    return rows

def cloudflare_probe(token):
    url=CF+"/accounts?per_page=50"; status,v=get(url,token)
    items=v.get("result") if isinstance(v,dict) and v.get("success") is True else None
    ids=[pick(x,("id","name","type")) for x in items if isinstance(x,dict) and isinstance(x.get("id"),str)] if isinstance(items,list) else None
    rows=[observation("cloudflare","credential-scoped","account_page",url,status,ids)]
    for x in ids or []:
        account="cloudflare:"+x["id"]; base=CF+"/accounts/"+urllib.parse.quote(x["id"],safe="")
        url=base+"/entitlements"; status,data=get(url,token)
        rows.append(observation("cloudflare",account,"entitlements",url,status,cloudflare_entitlements(data)))
        url=base+"/subscriptions"; status,data=get(url,token)
        subscriptions=data.get("result") if isinstance(data,dict) and data.get("success") is True and isinstance(data.get("result"),list) else None
        rows.append(observation("cloudflare",account,"subscriptions",url,status,subscriptions))
    return rows

def modal_probe(secrets):
    source="modal billing summary --for YYYY-MM --json"
    keys=("MODAL_TOKEN_ID","MODAL_TOKEN_SECRET")
    if not all(secrets.get(k) for k in keys): return [observation("modal","unverified","billing_summary",source,None,None)]
    env={k:v for k,v in os.environ.items() if k not in keys}
    env.update({k:secrets[k] for k in keys})
    period=dt.datetime.now(UTC).strftime("%Y-%m")
    try:
        p=subprocess.run(["modal","billing","summary","--for",period,"--json"],env=env,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=20,check=False)
        data=modal_usage(json.loads(p.stdout)) if p.returncode==0 and len(p.stdout)<=2_000_000 else None
        row=observation("modal","credential-scoped-workspace","billing_summary",source,200 if p.returncode==0 else None,data)
    except (OSError,ValueError,subprocess.TimeoutExpired):
        row=observation("modal","credential-scoped-workspace","billing_summary",source,None,None)
    row["requested_period"]=period
    row["http_status"]=None
    return [row]

def codex_probe():
    data,status=read_codex()
    account=data["account"] if data else "unverified-local-account"
    row=observation("codex",account,"quota_windows","codex app-server account/rateLimits/read",200 if data else None,data)
    row["status"]=status
    row["http_status"]=None
    return [row]

def guest_probe():
    try:
        data=local_capacity()
        row=observation("vps","configured-guest","guest_capacity","/proc/meminfo; statvfs /; cpu_count; getloadavg",200,data)
    except (OSError,ValueError):
        row=observation("vps","configured-guest","guest_capacity","/proc/meminfo; statvfs /; cpu_count; getloadavg",None,None)
    row["http_status"]=None
    return [row]

@contextlib.contextmanager
def collection_lock(root, timeout=5):
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    if root.is_symlink() or root.stat().st_mode & 0o077: raise PermissionError("private directory required")
    fd=os.open(root/".collection.lock",os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        deadline=time.monotonic()+timeout
        while True:
            try:
                fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);break
            except BlockingIOError:
                if time.monotonic()>=deadline:raise TimeoutError("collection busy")
                time.sleep(.05)
        yield
    finally:
        os.close(fd)

def save_snapshot(root, data):
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    if root.is_symlink() or root.stat().st_mode & 0o077: raise PermissionError("private directory required")
    name=dt.datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%f")+"-"+uuid.uuid4().hex+".json"
    path=root/name
    fd,tmp=tempfile.mkstemp(dir=root,prefix=".pending-")
    try:
        with os.fdopen(fd,"w") as f:
            json.dump(data,f,sort_keys=True); f.write("\n"); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
        dfd=os.open(root,os.O_DIRECTORY)
        try: os.fsync(dfd)
        finally: os.close(dfd)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return path

def fetch_secret(secret_id):
    """Vault retrieval shared by full collection and scoped refresh. Never printed."""
    if not secret_id: return None
    try:
        ident=str(uuid.UUID(secret_id))
        raw=subprocess.check_output(["ases-bws","secret","get",ident],stderr=subprocess.DEVNULL,timeout=15)
        row=json.loads(raw)
        return row["value"] if row.get("id")==ident and isinstance(row.get("value"),str) else None
    except (OSError,ValueError,KeyError,subprocess.SubprocessError): return None

def collect(root, inventory_path, bindings_path):
    if bindings_path.is_symlink() or bindings_path.stat().st_mode & 0o077:
        raise PermissionError("private bindings file required")
    config=json.loads(bindings_path.read_text())
    if config.get("version")!=0: raise ValueError("unknown bindings version")
    metadata=config["inventory_metadata"]
    provider_counts=metadata["provider_counts"]
    dispositions=config.get("inventory_dispositions",{})
    historical={x["id"] for x in json.loads(inventory_path.read_text())["records"]}
    inventory=[]
    for id in sorted(historical | set(provider_counts) | set(dispositions)):
        count=provider_counts.get(id,{})
        inventory.append({"historical_id":id,"historical_record":id in historical,
          "credential_entries_present":count.get("present"),"credential_entries_expected":count.get("expected"),
          "metadata_observed_at":metadata["observed_at"],
          "disposition":dispositions.get(id,"unreconciled"),"account_entitlement":"unknown"})
    secret=fetch_secret
    def gh(binding): return github_probe(binding["alias"],secret(binding["secret_id"]))
    def gl(): return gitlab_probe(secret(config.get("gitlab")))
    def cf(): return cloudflare_probe(secret(config.get("cloudflare")))
    def mo(): return modal_probe({k:secret(config.get("modal",{}).get(k)) for k in ("MODAL_TOKEN_ID","MODAL_TOKEN_SECRET")})
    def bound(provider,ref):
        token=secret(ref)
        return load_probe(provider)(lambda url,body=None:get(url,token,body=body) if body is not None else get(url,token))
    tasks=[(gh,(binding,)) for binding in config.get("github",[])]+[(gl,()),(cf,()),(mo,()),(guest_probe,())]
    for provider in PROBE_ADAPTERS:
        ref=config.get(provider)
        if isinstance(ref,str) and ref: tasks.append((bound,(provider,ref)))
    if config.get("monitor_codex_local",False): tasks.append((codex_probe,()))
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for future in [pool.submit(fn,*args) for fn,args in tasks]: rows.extend(future.result())
    path=save_snapshot(root,{"version":0,"inventory":inventory,"observations":rows,"vault_entry_count":metadata["vault_entries"],"inventory_metadata_observed_at":metadata["observed_at"]})
    counts={}
    for row in rows:
        k=row["provider"]+":"+row["kind"]+":"+row["status"];counts[k]=counts.get(k,0)+1
    print(json.dumps({"snapshot":path.name,"observations":counts,"historical_records":len(historical),"historical_with_credential_metadata":sum(x["historical_record"] and (x["credential_entries_present"] or 0)>0 for x in inventory),"additional_provider_mappings":len(set(provider_counts)-historical),"vault_entries":metadata["vault_entries"],"admission_authority":False},sort_keys=True))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--state-dir",type=Path,required=True)
    p.add_argument("--inventory",type=Path,default=Path(__file__).with_name("known_accounts_v1.json"))
    p.add_argument("--bindings",type=Path,required=True)
    a=p.parse_args()
    try:
        with collection_lock(a.state_dir):collect(a.state_dir,a.inventory,a.bindings)
    except Exception as e: raise SystemExit("collection failed: "+type(e).__name__) from None
