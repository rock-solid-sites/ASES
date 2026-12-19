"""Local, read-only availability interface. Not a scheduler or admission gate."""
import argparse
import datetime as dt
import json
import math
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from live_observation_v0 import (save_snapshot, codex_probe, guest_probe, collection_lock,
                                 fetch_secret, get, PROBE_ADAPTERS, load_probe)
from capacity_observation_v1 import iso, percent, number
from mistral_observation_v1 import PLAN_KINDS, UNVERIFIED_ACCOUNT, mistral_probe
from deepseek_observation_v1 import BALANCE_FIELDS

UTC=dt.timezone.utc
TTL={"cloudflare":300,"phoenix-grove":300,"vercel":300,"openrouter":300,"codex":120,"vps":15,"mistral":300,"deepseek":300,"groq":300}  # adapter TTLs are provisional defaults
USAGE_TTL=4*3600
LOCAL_REFRESHABLE={"codex","vps"}  # local probes; adapter providers come from PROBE_ADAPTERS
REFRESHABLE=LOCAL_REFRESHABLE|set(PROBE_ADAPTERS)  # overview refresh-all default
KNOWN={"vercel","openrouter","codex","vps","github","gitlab","modal","cloudflare","opencode","phoenix-grove","mistral","deepseek","groq","cerebras","vaaya","axforge"}
FAILURES={"unavailable","unauthorized","forbidden","rate_limited","not_found","invalid_response","http_error","rpc_error","response_too_large"}

def result(provider,state,account=None,bound=False,**extra):
    return {"schema_version":1,"provider":provider,"state":state,"account":account,
            "account_bound":bound,"admission_authority":False,"reservable":False,**extra}

def as_time(value):
    normalized=iso(value)
    return dt.datetime.fromisoformat(normalized) if normalized else None

def evaluate(provider,rows,now,expected_account=None):
    def out(state,account=None,**kwargs):
        return result(provider,state,account,expected_account is not None and expected_account==account,**kwargs)
    rows=[r for r in rows if isinstance(r,dict) and r.get("provider")==provider]
    if provider in ("vaaya","axforge"):
        selected=[r for r in rows if r.get("kind")=="inference_access" and r.get("status")=="observed"]
        if len(selected)!=1:return out("unknown")
        r=selected[0]; observed=as_time(r.get("observed_at"))
        if observed is None or observed>now:return out("invalid")
        if (now-observed).total_seconds()>=USAGE_TTL:return out("stale",r.get("account"))
        data=r.get("data")
        if not isinstance(data,dict) or data.get("http_status")!=200 or not isinstance(data.get("model"),str):return out("invalid")
        return out("usage_only",r.get("account"),inference_model=data["model"],model_count=data.get("model_count"),observed_at=r["observed_at"],note="Cached successful inference; free balance unknown; --refresh unsupported; not admission authority")
    if provider=="cerebras":
        selected=[r for r in rows if r.get("kind")=="inference_access" and r.get("status")=="observed"]
        if len(selected)!=2 or {r.get("account") for r in selected}!={"cerebras:primary","cerebras:gmail"}:return out("unknown")
        accounts=[]
        for r in sorted(selected,key=lambda x:x["account"]):
            observed=as_time(r.get("observed_at"))
            if observed is None or observed>now:return out("invalid")
            if (now-observed).total_seconds()>=USAGE_TTL:return out("stale")
            data=r.get("data")
            if not isinstance(data,dict) or data.get("http_status") not in (200,402):return out("invalid")
            accounts.append({"account":r["account"],"http_status":data["http_status"],"inference_available":data["http_status"]==200,"rate_limits":data.get("rate_limits"),"source":"live_inference_probe","balance_usd":None})
        return out("usage_only",accounts=accounts,observed_at=max(r["observed_at"] for r in selected),note="Cached inference access only; balance not retrieved; --refresh unsupported")
    kind={"cloudflare":"workers_ai_daily","phoenix-grove":"quota_windows","vercel":"credit_balance","openrouter":"credit_balance","codex":"quota_windows","vps":"guest_capacity","mistral":"allowance","deepseek":"balance","groq":"rate_limits"}.get(provider)
    if kind:rows=[r for r in rows if r.get("kind")==kind]
    if not rows:return out("unknown")
    accounts={r.get("account") for r in rows if r.get("status")=="observed" and isinstance(r.get("account"),str)}
    if not accounts:
        states={r.get("status") for r in rows}
        return out(next(iter(states)) if len(states)==1 and states<=FAILURES else "unavailable")
    if expected_account is not None:
        if expected_account not in accounts:return out("account_mismatch")
        account=expected_account
    elif len(accounts)!=1:
        return out("ambiguous",account_count=len(accounts))
    else:account=next(iter(accounts))
    selected=[r for r in rows if r.get("account")==account]
    if not kind:
        # Identity/entitlement/billing are different observations, not capacity.
        observed=[r for r in selected if r.get("status")=="observed"]
        if not observed:return out("unknown",account)
        times=[as_time(r.get("observed_at")) for r in observed]
        if any(t is None or t>now for t in times):return out("invalid",account)
        if all((now-t).total_seconds()>=USAGE_TTL for t in times):return out("stale",account)
        return out("usage_only",account,kinds=sorted({r.get("kind","unknown") for r in observed}),
                   denied_kinds=sorted({r.get("kind","unknown") for r in selected if r.get("status")!="observed"}))
    if len(selected)!=1:return out("invalid",account)
    row=selected[0]; observed=as_time(row.get("observed_at"))
    if observed is None or observed>now:return out("invalid",account)
    ttl=TTL[provider]; age=(now-observed).total_seconds()
    meta={"observed_at":observed.isoformat(),"age_seconds":age,"ttl_seconds":ttl}
    if age>=ttl:return out("stale",account,**meta)
    data=row.get("data")
    if not isinstance(data,dict):return out("invalid",account,**meta)
    if provider=="groq":
        limits=data.get("limits")
        if not isinstance(limits,dict) or not isinstance(data.get("model"),str):return out("invalid",account,**meta)
        keys=("limit-requests","remaining-requests","limit-tokens","remaining-tokens")
        if any(type(limits.get(k)) is not int or limits[k]<0 for k in keys):return out("invalid",account,**meta)
        if any(not isinstance(limits.get(k),str) for k in ("reset-requests","reset-tokens")):return out("invalid",account,**meta)
        return out("usage_only",account,groq_rate_limits=data,**meta)
    if provider=="cloudflare":
        from cloudflare_usage_v1 import ACCOUNT_ID, DAILY_FREE_NEURONS
        from gateway_balance_v1 import amount
        try:
            used=amount(data["reported_neurons"])
            remaining=amount(data["estimated_remaining_neurons"])
            reset=as_time(data["reset_at"])
            day=dt.date.fromisoformat(data["date"])
            expected_reset=dt.datetime.combine(day+dt.timedelta(days=1),dt.time(),tzinfo=UTC)
            if account!="cloudflare:"+ACCOUNT_ID or used<0 or remaining!=max(0,DAILY_FREE_NEURONS-used) or data["daily_free_neurons"]!=DAILY_FREE_NEURONS or reset!=expected_reset or observed.date()!=day:
                raise ValueError("invalid daily allowance")
            count=data["reported_requests"]; present=data["analytics_row_present"]
            if type(count) is not int or count<0 or type(present) is not bool or (not present and (used!=0 or count!=0)) or data["billing_plan"] != "free" or data["billing_plan_source"] != "operator_confirmed":
                raise ValueError("invalid analytics")
        except (KeyError,ValueError,TypeError,InvalidOperation):return out("invalid",account,**meta)
        if reset<=now:return out("stale",account,**meta)
        return out("usage_only",account,workers_ai_daily=data,**meta)
    if provider in ("vercel","openrouter"):
        from gateway_balance_v1 import amount
        try:
            remaining=amount(data["remaining"]); used=amount(data["used"])
            if data["currency"]!="USD" or used<0: raise ValueError()
        except (KeyError,ValueError,TypeError,InvalidOperation): return out("invalid",account,**meta)
        return result(provider,"observed_headroom" if remaining>0 else "exhausted",account,False,credit_balance={"currency":"USD","remaining":str(remaining),"used":str(used)},**meta)
    if provider=="phoenix-grove":
        windows=data.get("windows")
        if not isinstance(windows,list) or not windows:return out("invalid",account,**meta)
        clean=[]; meters=set()
        for w in windows:
            if not isinstance(w,dict):return out("invalid",account,**meta)
            meter=w.get("meter"); remaining=w.get("remaining_percent"); reset=as_time(w.get("resets_at"))
            if meter not in ("weekly","daily") or meter in meters or not percent(remaining) or reset is None:return out("invalid",account,**meta)
            if reset<=now:return out("stale",account,**meta)
            meters.add(meter); clean.append(dict(w,resets_at=reset.isoformat()))
        if "weekly" not in meters:return out("invalid",account,**meta)
        return result(provider,"exhausted" if any(w["remaining_percent"]==0 for w in clean) else "observed_headroom",account,False,windows=clean,**meta)
    if provider=="codex":
        if data.get("account")!=account:return out("invalid",account,**meta)
        windows=data.get("windows")
        if not isinstance(windows,list) or not windows:return out("invalid",account,**meta)
        meters=set(); clean=[]
        for w in windows:
            if not isinstance(w,dict):return out("invalid",account,**meta)
            name=w.get("meter"); p=w.get("remaining_percent"); reset=as_time(w.get("resets_at"))
            if not isinstance(name,str) or not name or name in meters or w.get("unit")!="percent_of_window" or not percent(p) or reset is None:
                return out("invalid",account,**meta)
            meters.add(name)
            if reset<=now:return out("stale",account,**meta)
            clean.append({"meter":name,"unit":"percent_of_window","remaining_percent":p,"resets_at":reset.isoformat()})
        flags={"ordinary_usage_allowed":data.get("ordinary_usage_allowed"),"spend_control_reached":data.get("spend_control_reached")}
        if flags["ordinary_usage_allowed"] is False or flags["spend_control_reached"] is True:state="blocked"
        elif flags["ordinary_usage_allowed"] is not True or flags["spend_control_reached"] is not False:state="unknown"
        elif any(w["remaining_percent"]==0 for w in clean):state="exhausted"
        else:state="observed_headroom"
        return out(state,account,windows=clean,**flags,**meta)
    if provider=="mistral":
        # Account-scoped Vibe subscription allowance. Observation only: the
        # unverified account cannot be bound, and a missing period reset makes
        # the allowance period unverifiable, so both read as unknown.
        if account==UNVERIFIED_ACCOUNT:return out("unknown",account,**meta)
        if data.get("account")!=account:return out("invalid",account,**meta)
        vals={}
        for k in ("initial","used","remaining","overage","usage_percentage"):
            x=data.get(k)
            if not number(x) or x<0:return out("invalid",account,**meta)
            vals[k]=x
        if vals["initial"]<=0:return out("invalid",account,**meta)
        if not math.isclose(vals["used"],vals["initial"]*vals["usage_percentage"]/100,rel_tol=1e-9,abs_tol=1e-12):return out("invalid",account,**meta)
        if not math.isclose(vals["remaining"],max(0.0,vals["initial"]-vals["used"]),rel_tol=1e-9,abs_tol=1e-12):return out("invalid",account,**meta)
        if not math.isclose(vals["overage"],max(0.0,vals["used"]-vals["initial"]),rel_tol=1e-9,abs_tol=1e-12):return out("invalid",account,**meta)
        currency=data.get("currency")
        if currency is not None and (not isinstance(currency,str) or not currency):return out("invalid",account,**meta)
        raw_reset=data.get("reset_at")
        reset=as_time(raw_reset) if raw_reset is not None else None
        if raw_reset is not None and reset is None:return out("invalid",account,**meta)
        payg=data.get("payg_enabled")
        if payg is not None and type(payg) is not bool:return out("invalid",account,**meta)
        plan=data.get("plan")
        if plan is not None and not isinstance(plan,str):return out("invalid",account,**meta)
        principal=data.get("principal")
        if principal is not None and principal not in PLAN_KINDS:return out("invalid",account,**meta)
        if reset is not None and reset<=now:return out("stale",account,**meta)
        fields={"allowance":{k:vals[k] for k in ("initial","used","remaining","overage","usage_percentage")},
                "currency":currency,"reset_at":reset.isoformat() if reset else None,
                "plan":plan,"principal":principal,"payg_enabled":payg,
                "overage_possible":payg if payg is not None else None}
        if reset is None:return out("unknown",account,reset_unknown=True,**fields,**meta)
        state="exhausted" if vals["remaining"]==0 else "observed_headroom"
        return out(state,account,**fields,**meta)
    if provider=="deepseek":
        # Credential-scoped balance: the endpoint returns no account identity,
        # so the account label is never a verified identity and account_bound
        # stays False even when the label itself is expected.
        def dout(state,**kwargs):return result(provider,state,account,False,**kwargs)
        if data.get("account")!=account:return dout("invalid",**meta)
        if type(data.get("is_available")) is not bool:return dout("invalid",**meta)
        balances=data.get("balances")
        if not isinstance(balances,list) or not balances:return dout("invalid",**meta)
        seen=set(); clean=[]; any_positive=False
        for b in balances:
            if not isinstance(b,dict):return dout("invalid",**meta)
            currency=b.get("currency")
            if not isinstance(currency,str) or not currency or currency in seen:return dout("invalid",**meta)
            seen.add(currency)
            entry={"currency":currency}
            for field in BALANCE_FIELDS:
                raw=b.get(field)
                if not isinstance(raw,str):return dout("invalid",**meta)
                try: value=Decimal(raw)
                except InvalidOperation: return dout("invalid",**meta)
                if not value.is_finite() or value<0:return dout("invalid",**meta)
                entry[field]=raw  # reported string, never estimated or aggregated
            if Decimal(entry["total_balance"])>0: any_positive=True
            clean.append(entry)
        fields={"is_available":data["is_available"],"balances":clean}
        if not data["is_available"]:
            # Provider-reported flag without documented further semantics:
            # reads as unknown, never as zero or exhausted.
            return dout("unknown",balance_available=False,**fields,**meta)
        if any_positive:return dout("observed_headroom",**fields,**meta)
        return dout("exhausted",**fields,**meta)  # every reported total is zero
    clean={}
    for k in ("memory","disk"):
        x=data.get(k)
        if not isinstance(x,dict):return out("invalid",account,**meta)
        total=x.get("total_bytes"); avail=x.get("available_bytes")
        if type(total) is not int or type(avail) is not int or total<=0 or not 0<=avail<=total:return out("invalid",account,**meta)
        clean[k]={"total_bytes":total,"available_bytes":avail}
    cpu=data.get("cpu")
    if not isinstance(cpu,dict) or type(cpu.get("logical_count")) is not int or cpu["logical_count"]<=0:return out("invalid",account,**meta)
    load=cpu.get("load_1_5_15")
    if not isinstance(load,list) or len(load)!=3 or any(type(x) not in (int,float) or not math.isfinite(x) or x<0 for x in load):return out("invalid",account,**meta)
    clean["cpu"]={"logical_count":cpu["logical_count"],"load_1_5_15":load}
    return out("observed_headroom" if all(x["available_bytes"]>0 for x in (clean["memory"],clean["disk"])) else "exhausted",account,guest=clean,**meta)

def latest_rows(root,provider):
    if not root.exists():return [],None
    if root.is_symlink() or root.stat().st_mode&0o077:raise PermissionError("private state required")
    # Publication names carry UTC time. Modification times can change after publication.
    paths=list(root.glob("*.json"))
    if any(not re.fullmatch(r"[0-9]{8}T[0-9]{6}(?:\.[0-9]{6})?-[0-9a-f]{32}\.json",p.name) for p in paths):
        raise ValueError("unqualified snapshot name")
    paths.sort(key=lambda p:p.name,reverse=True)
    for path in paths:
        if path.is_symlink() or not path.is_file() or path.stat().st_mode&0o077 or path.stat().st_size>8_000_000:
            raise ValueError("unqualified snapshot")
        try:doc=json.loads(path.read_text())
        except (ValueError,OSError) as e:raise ValueError("invalid snapshot") from e
        if not isinstance(doc,dict) or doc.get("version")!=0 or not isinstance(doc.get("observations"),list):raise ValueError("invalid snapshot")
        scope=doc.get("scope")
        if scope is not None:
            if not isinstance(scope,list) or not scope or any(not isinstance(k,str) for k in scope):raise ValueError("invalid scope")
            if provider not in scope:continue
        # A full snapshot, or an explicit scoped refresh, supersedes old data even if absent.
        if any(not isinstance(r,dict) for r in doc["observations"]):raise ValueError("invalid observation")
        return [r for r in doc["observations"] if r.get("provider")==provider],path.name
    return [],None

def refresh_provider(root,bindings,provider,*,secret_fn=None,get_fn=None):
    # Qualification is derived at call time from the adapter registry, so a
    # newly registered adapter is refreshable without editing this module.
    if provider not in LOCAL_REFRESHABLE and provider not in PROBE_ADAPTERS and provider!="groq":raise ValueError("provider refresh not qualified")
    if provider=="codex":
        if bindings.is_symlink() or bindings.stat().st_mode&0o077:raise PermissionError("private bindings required")
        cfg=json.loads(bindings.read_text())
        if cfg.get("version")!=0 or cfg.get("monitor_codex_local") is not True:raise PermissionError("Codex opt-in required")
    elif provider=="groq":
        if bindings.is_symlink() or bindings.stat().st_mode&0o077:raise PermissionError("private bindings required")
        cfg=json.loads(bindings.read_text())
        if cfg.get("version")!=0:raise ValueError("unknown bindings version")
        ref=cfg.get("groq")
        if not isinstance(ref,str) or not ref:raise PermissionError("groq binding required")
        token=(secret_fn or fetch_secret)(ref)
        if not token:raise PermissionError("groq credential unavailable")
        from groq_observation_v1 import observe
        with collection_lock(root):
            rows=observe(token)
            path=save_snapshot(root,{"version":0,"scope":[provider],"observations":rows})
            return rows,path.name
    elif provider in PROBE_ADAPTERS:
        # Authorized read-only observation through the established bindings
        # convention: a vault secret reference in a private bindings file
        # (keyed by provider name), retrieved by the observer's standard
        # transport. The credential is never printed; secret_fn/get_fn are
        # injectable for local tests. Binding checks, secret retrieval,
        # collection locking and snapshot persistence are shared by every
        # registered adapter; only the probe differs.
        if bindings.is_symlink() or bindings.stat().st_mode&0o077:raise PermissionError("private bindings required")
        cfg=json.loads(bindings.read_text())
        if cfg.get("version")!=0:raise ValueError("unknown bindings version")
        ref=cfg.get(provider)
        if not isinstance(ref,str) or not ref:raise PermissionError(provider+" binding required")
        token=(secret_fn or fetch_secret)(ref)
        if not token:raise PermissionError(provider+" credential unavailable")
        with collection_lock(root):
            rows=load_probe(provider)(lambda url,body=None:(get_fn or get)(url,token,body=body) if body is not None else (get_fn or get)(url,token))
            path=save_snapshot(root,{"version":0,"scope":[provider],"observations":rows})
            return rows,path.name
    with collection_lock(root):
        rows=(codex_probe if provider=="codex" else guest_probe)()
        path=save_snapshot(root,{"version":0,"scope":[provider],"observations":rows})
        return rows,path.name

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--provider",required=True,choices=sorted(KNOWN))
    p.add_argument("--account",help="Exact expected provider account ID; optional discovery mode")
    p.add_argument("--state-dir",type=Path,required=True)
    p.add_argument("--bindings",type=Path,required=True)
    p.add_argument("--refresh",action="store_true")
    a=p.parse_args()
    try:
        rows,ref=refresh_provider(a.state_dir,a.bindings,a.provider) if a.refresh else latest_rows(a.state_dir,a.provider)
        value=evaluate(a.provider,rows,dt.datetime.now(UTC),a.account)
        value["snapshot"]=ref
    except (OSError,ValueError,TimeoutError):
        value=result(a.provider,"refresh_unavailable" if a.refresh else "invalid")
        value["snapshot"]=None
    print(json.dumps(value,sort_keys=True))
    return 0 if value["state"] in ("observed_headroom","usage_only") else 2

if __name__=="__main__":raise SystemExit(main())
