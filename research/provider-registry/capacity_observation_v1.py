"""Non-authorizing, provider-specific remaining-capacity observations."""
import datetime as dt
import json
import math
import os
from pathlib import Path
import selectors
import signal
import subprocess
import time

UTC=dt.timezone.utc
GO_USAGE_URL="https://opencode.ai/inference/go/v1/usage"
GROVE_USAGE_URL="https://api.pgsgrove.com/v1/usage"

def number(v):
    return type(v) in (int,float) and math.isfinite(v)

def percent(v):
    return number(v) and 0<=v<=100

def iso(value):
    if not isinstance(value,str): return None
    try:
        t=dt.datetime.fromisoformat(value.replace("Z","+00:00"))
        return t.astimezone(UTC).isoformat() if t.tzinfo else None
    except (ValueError,OverflowError): return None

def epoch(value):
    if type(value) is not int or value<=0: return None
    try: return dt.datetime.fromtimestamp(value,UTC).isoformat()
    except (ValueError,OverflowError,OSError): return None

def window(name, remaining, resets, **extra):
    return {"meter":name,"unit":"percent_of_window","remaining_percent":remaining,"resets_at":resets,**extra}

def parse_go(v):
    u=v.get("usage") if isinstance(v,dict) else None
    if not isinstance(u,dict): return None
    rows=[]
    for name in ("rolling","weekly","monthly"):
        x=u.get(name)
        if not isinstance(x,dict): return None
        p=x.get("percent"); reset=iso(x.get("resetsAt")); status=x.get("status")
        if type(p) is not int or not percent(p) or not reset or status not in ("ok","rate-limited"): return None
        if (p==100)!=(status=="rate-limited"): return None
        rows.append(window(name,100-p,reset,provider_status=status))
    return rows

def parse_grove(v):
    m=v.get("meter") if isinstance(v,dict) else None
    if not isinstance(m,dict): return None
    rows=[]
    for name,reset_field in (("window","resets_at"),("week","resets_at"),("month","renews_at"),("flash","full_at")):
        if name not in m or m[name] is None: continue
        x=m[name]
        if not isinstance(x,dict) or not percent(x.get("percent_left")): return None
        reset=iso(x.get(reset_field))
        if name!="flash" and reset is None: return None
        extra={}
        for field in ("pacing","open","bank_covering"):
            if type(x.get(field)) is bool:extra[field]=x[field]
        if name=="flash":
            # Full refill is not a fixed quota reset.
            extra["full_at"]=reset
            extra["next_at"]=iso(x.get("next_at"))
            reset=None
        rows.append(window(name,x["percent_left"],reset,**extra))
    if not rows: return None
    result={"windows":rows}
    b=m.get("bank")
    if isinstance(b,dict) and all(number(b.get(k)) and b[k]>=0 for k in ("days","cap_days")) and b["days"]<=b["cap_days"]:
        result["bank"]={"days":b["days"],"cap_days":b["cap_days"]}
    if percent(m.get("available_now_percent_of_window")):result["available_now_percent_of_window"]=m["available_now_percent_of_window"]
    if type(m.get("walled")) is bool:result["walled"]=m["walled"]
    if isinstance(m.get("limited_by"),str):result["limited_by"]=m["limited_by"]
    result["resume_at"]=iso(m.get("resume_at"))
    return result

def parse_codex(v):
    if not isinstance(v,dict) or not isinstance(v.get("accountId"),str) or not v["accountId"]: return None
    base=v.get("rateLimits"); multi=v.get("rateLimitsByLimitId")
    if not isinstance(base,dict): return None
    buckets={}
    bid=base.get("limitId")
    if not isinstance(bid,str) or not bid:return None
    buckets[bid]=base
    if isinstance(multi,dict):
        for k,w in multi.items():
            if not isinstance(k,str) or not isinstance(w,dict) or w.get("limitId")!=k:return None
            if k in buckets and any(buckets[k].get(f)!=w.get(f) for f in ("primary","secondary")):return None
            buckets[k]=w
    rows=[]
    for k,b in buckets.items():
        for name in ("primary","secondary"):
            x=b.get(name)
            if x is None:continue
            if not isinstance(x,dict):return None
            p=x.get("usedPercent"); duration=x.get("windowDurationMins"); reset=epoch(x.get("resetsAt"))
            if not percent(p) or type(duration) is not int or duration<=0 or reset is None:return None
            rows.append(window(k+":"+name,100-p,reset,duration_minutes=duration))
    if not rows:return None
    return {"account":"codex:"+v["accountId"],"windows":rows,
            "plan":base.get("planType") if isinstance(base.get("planType"),str) else None,
            "ordinary_usage_allowed":v.get("ordinaryUsageAllowed") if type(v.get("ordinaryUsageAllowed")) is bool else None,
            "spend_control_reached":base.get("spendControlReached") if type(base.get("spendControlReached")) is bool else None}

def usable_meter(meter, observed_at, now, ttl_seconds):
    """Only freshness/nonzero eligibility; never a grant or a job fit test."""
    try:
        p=meter["remaining_percent"]; reset=iso(meter.get("resets_at"))
        return percent(p) and p>0 and reset is not None and 0<=(now-observed_at).total_seconds()<ttl_seconds and now<dt.datetime.fromisoformat(reset)
    except (KeyError,ValueError,TypeError):return False

def parse_meminfo(text):
    values={}
    for line in text.splitlines():
        parts=line.split()
        if len(parts)==3 and parts[0] in ("MemTotal:","MemAvailable:") and parts[2]=="kB":
            try:values[parts[0]]=int(parts[1])*1024
            except ValueError:return None
    total=values.get("MemTotal:"); avail=values.get("MemAvailable:")
    if total is None or avail is None or not 0<=avail<=total or total==0:return None
    return {"total_bytes":total,"available_bytes":avail}

def local_capacity():
    mem=parse_meminfo(Path("/proc/meminfo").read_text())
    if mem is None:raise ValueError("missing guest memory")
    st=os.statvfs("/")
    return {"memory":mem,"disk":{"mount":"/","total_bytes":st.f_blocks*st.f_frsize,"available_bytes":st.f_bavail*st.f_frsize},
      "cpu":{"logical_count":os.cpu_count(),"load_1_5_15":list(os.getloadavg())},
      "scope":"guest_observation_not_provider_entitlement","admission_authority":False}

def read_codex(timeout=12):
    """Official local stdio API, no thread start, no login, no model call."""
    p=None
    try:
        p=subprocess.Popen(["codex","app-server","--listen","stdio://"],stdin=subprocess.PIPE,
                           stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=0,start_new_session=True)
        for x in ({"id":1,"method":"initialize","params":{"clientInfo":{"name":"ases-resource-observer","version":"0.1.0"}}},
                  {"method":"initialized"},{"id":2,"method":"account/rateLimits/read"}):
            p.stdin.write((json.dumps(x)+"\n").encode());p.stdin.flush()
        deadline=time.monotonic()+timeout; buf=b""
        with selectors.DefaultSelector() as s:
            s.register(p.stdout,selectors.EVENT_READ)
            while time.monotonic()<deadline:
                if not s.select(max(0,deadline-time.monotonic())):break
                chunk=os.read(p.stdout.fileno(),65536)
                if not chunk:break
                buf+=chunk
                if len(buf)>2_000_000:return None,"response_too_large"
                while b"\n" in buf:
                    line,buf=buf.split(b"\n",1)
                    try:x=json.loads(line)
                    except ValueError:continue
                    if not isinstance(x,dict) or x.get("id")!=2:continue
                    if "result" in x:
                        parsed=parse_codex(x["result"])
                        return parsed,"observed" if parsed is not None else "invalid_response"
                    return None,"rpc_error"
        return None,"unavailable"
    except (OSError,ValueError):return None,"unavailable"
    finally:
        if p is not None:
            try:os.killpg(p.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            try:p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                try:os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                p.wait()
            for stream in (p.stdin,p.stdout):
                if stream:stream.close()
