#!/usr/bin/env python3
"""Strict, read-only CLI dispatch. Full results and receipts are retained."""
import json, os, re, subprocess, sys
from pathlib import Path, PurePosixPath

MARKER = "codegraph-v1\n"
OPS = {
    "explore": {"question", "max_files"},
    "query": {"symbol", "kind", "limit"},
    "node": {"symbol", "file", "offset", "limit", "symbols_only"},
    "callers": {"symbol", "file", "limit"},
    "callees": {"symbol", "file", "limit"},
    "impact": {"symbol", "file", "depth"},
    "implementations": {"symbol", "file", "depth"},
    "context": {"question", "max_nodes", "no_code"},
    "files": {"filter", "pattern", "tests", "max_depth"},
    "affected": {"paths", "depth", "filter", "cross_tier"},
    "cycles": set(),
    "status": set(),
}
JSON_OPS = set(OPS) - {"explore", "node"}
KINDS = set("file function class struct trait interface method enum enum_member constant variable property import type_alias route component module namespace constructor parameter field".split())

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def unique(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, "Duplicate request key")
        obj[k] = v
    return obj

def string(v, label, limit=2000):
    require(isinstance(v, str) and 0 < len(v) <= limit and v == v.strip()
            and not v.startswith("-") and "\x00" not in v, "Invalid " + label)
    return v

def path(v):
    v = string(v, "source path", 1024)
    p = PurePosixPath(v)
    require(not p.is_absolute() and "\\" not in v and str(p) == v and p.parts
            and all(x not in {".", "..", ".git", ".codegraph"} for x in p.parts)
            and all(ord(c) >= 32 for c in v), "Invalid relative source path")
    return v

def glob(v):
    v = string(v, "glob", 300)
    require(not v.startswith("/") and "\\" not in v and ".." not in v.split("/")
            and all(ord(c) >= 32 for c in v), "Invalid glob")
    return v

def build(req):
    require(isinstance(req, dict), "Request must be an object")
    op = req.get("op")
    require(isinstance(op, str) and op in OPS, "Unsupported operation")
    require(set(req) <= OPS[op] | {"op"}, "Unknown operation argument")
    args, positional, paths = [op], [], []
    def num(key, flag, lo, hi, default=None):
        if key in req or default is not None:
            v = req.get(key, default)
            require(type(v) is int and lo <= v <= hi, "Invalid numeric "+key)
            args.extend([flag,str(v)])
    def flag(key, cli):
        if key in req:
            require(type(req[key]) is bool,"Invalid boolean "+key)
            if req[key]:
                args.append(cli)
    def src(key, cli):
        if key in req:
            p = path(req[key])
            args.extend([cli,p])
            paths.append(p)
    def sym():
        v = string(req.get("symbol"), "symbol", 512)
        require("/" not in v and "\\" not in v, "Use file for a path")
        positional.append(v)
    if op in {"explore","context"}:
        positional.append(string(req.get("question"),"question"))
        if op == "explore":
            num("max_files","--max-files",1,40)
        else:
            num("max_nodes","--max-nodes",1,100)
            flag("no_code","--no-code")
            args.extend(["--format","json"])
    elif op == "query":
        sym()
        if "kind" in req:
            require(isinstance(req["kind"],str) and req["kind"] in KINDS,"Invalid node kind")
            args.extend(["--kind",req["kind"]])
        num("limit","--limit",1,500,100)
    elif op == "node":
        require("symbol" in req or "file" in req,"Node requires symbol or file")
        if "symbol" in req:
            sym()
            require(not ({"offset","limit","symbols_only"} & set(req)),"Line options require file mode")
        src("file","--file")
        num("offset","--offset",1,1000000)
        num("limit","--limit",1,1000)
        flag("symbols_only","--symbols-only")
    elif op in {"callers","callees","impact","implementations"}:
        sym()
        src("file","--file")
        if op in {"callers","callees"}:
            num("limit","--limit",1,500,100)
        else:
            num("depth","--depth",1,6)
    elif op == "files":
        src("filter","--filter")
        if "pattern" in req:
            args.extend(["--pattern",glob(req["pattern"])])
        if "tests" in req:
            require(type(req["tests"]) is bool,"Invalid tests filter")
            args.append("--tests" if req["tests"] else "--no-tests")
        num("max_depth","--max-depth",1,20)
    elif op == "affected":
        ps = req.get("paths")
        require(isinstance(ps,list) and 1 <= len(ps) <= 30,"Affected requires 1..30 paths")
        for p in ps:
            p = path(p)
            positional.append(p)
            paths.append(p)
        num("depth","--depth",1,10)
        if "filter" in req:
            args.extend(["--filter",glob(req["filter"])])
        flag("cross_tier","--cross-tier")
    if op in JSON_OPS and op != "context":
        args.append("--json")
    if positional:
        args.extend(["--",*positional])
    return {"op":op,"argv":args,"paths":paths,"request":req,"json":op in JSON_OPS}

def parse(body):
    if not body.startswith(MARKER):
        return [build({"op":"explore","question":body.strip()})]
    require(len(body)<=24000,"Structured request too large")
    payload = json.loads(body[len(MARKER):], object_pairs_hook=unique)
    require(isinstance(payload,dict) and set(payload)=={"requests"},"Expected requests object")
    rs = payload["requests"]
    require(isinstance(rs,list) and 1<=len(rs)<=20,"Expected 1..20 operations")
    return [build(r) for r in rs]

def validate_paths(plan,root):
    for item in plan:
        for p in item["paths"]:
            t = root/p
            require(t.exists() and t.resolve().is_relative_to(root) and
                    all(not (root/Path(*PurePosixPath(p).parts[:i])).is_symlink()
                        for i in range(1,len(PurePosixPath(p).parts)+1)),
                    "Source selector outside pinned checkout, missing or symlink")
            if item["op"]!="files":
                require(t.is_file() and subprocess.run(
                    ["git","--literal-pathspecs","-C",str(root),"ls-files","--error-unmatch","--",p],
                    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0,
                    "Source selector must identify a tracked file")

def dump(p,obj):
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

def shorten(s,n):
    if len(s)<=n:
        return s
    return (s[:n].rsplit("\n",1)[0] or s[:n])+"\n[Comment preview shortened; retrieve full artifact.]"

def summary(data):
    if isinstance(data,list):
        return {"items":len(data),"first_items":data[:2]}
    if isinstance(data,dict):
        return {k:(len(v) if isinstance(v,list) else v) for k,v in data.items()
                if isinstance(v,(list,str,int,float,bool)) or v is None}
    return data

def execute(plan,engine,source,out,home):
    root = Path(source).resolve()
    validate_paths(plan,root)
    out.mkdir(parents=True,exist_ok=True)
    (home/"tmp").mkdir(parents=True,exist_ok=True)
    env = {"PATH":os.environ["PATH"],"HOME":str(home),"TMPDIR":str(home/"tmp"),
           "LANG":"C.UTF-8","NO_COLOR":"1","CODEGRAPH_NO_DAEMON":"1",
           "CODEGRAPH_NO_WATCH":"1","CODEGRAPH_TELEMETRY":"0"}
    receipts, previews = [], []
    limit = min(30000,28000//len(plan))
    for i,item in enumerate(plan,1):
        name=f"{i:02d}-{item['op']}"
        output=out/(name+(".json" if item["json"] else ".txt"))
        stderr=out/(name+".stderr.txt")
        with output.open("wb") as f, stderr.open("wb") as e:
            try:
                rc=subprocess.run([engine,*item["argv"]],cwd=root,env=env,stdin=subprocess.DEVNULL,
                                  stdout=f,stderr=e,timeout=100).returncode
            except subprocess.TimeoutExpired:
                rc=124
        text=output.read_text(encoding="utf-8",errors="replace")
        err=stderr.read_text(encoding="utf-8",errors="replace")
        data=None
        valid=not item["json"]
        if item["json"]:
            try:
                data=json.loads(text)
                valid=True
            except ValueError:
                pass
        d=data if isinstance(data,dict) else {}
        cycles=item["op"]=="cycles" and type(d.get("count")) is int and d["count"]>0 and \
               isinstance(d.get("cycles"),list) and len(d["cycles"])==d["count"] and rc==1
        ok=(rc==0 or cycles) and valid and bool(text.strip())
        empty=data==[] or d.get("count")==0 or d.get("total")==0
        limited=bool(d.get("truncated")) or bool(re.search(r"truncat|not shown|more results|more files|limit",err,re.I)) \
                or (item["op"]=="explore" and bool(re.search(r"not shown|truncat|more files",text,re.I)))
        receipt={"request":item["request"],"op":item["op"],"exit_code":rc,
                 "status":"ok" if ok else "failed","stdout":output.name,"stderr":stderr.name,
                 "stdout_bytes":output.stat().st_size,"stderr_bytes":stderr.stat().st_size,
                 "json_valid":valid,"cycles_found":cycles,"ambiguous":d.get("ambiguous"),
                 "filtered_out":d.get("filteredOut"),"upstream_limit_indicated":limited,"empty_indicated":empty}
        receipts.append(receipt)
        header=f"### {name} — {receipt['status']}\nFull output: {output.name} ({receipt['stdout_bytes']} bytes); diagnostics: {stderr.name}.\n"
        if cycles:
            header+="Exit 1 means circular imports detected, not query failure.\n"
        if limited or receipt["ambiguous"] or receipt["filtered_out"]:
            header+="Upstream indicates limit, ambiguity or unmatched selector; inspect complete output.\n"
        if empty:
            header+="Empty result indicated; not proof of absence.\n"
        if len(text)<=limit:
            preview=text
        elif item["json"]:
            s=json.dumps(summary(data),ensure_ascii=False,indent=2) if valid else ""
            preview=("Bounded JSON summary, not complete output:\n"+s if s and len(s)<=limit
                     else "Retrieve complete raw output from artifact.")
        else:
            preview=shorten(text,limit)
            if preview.count("\x60\x60\x60")%2:
                preview+="\n\x60\x60\x60"
        if err:
            header+="Diagnostics preview: "+shorten(err,min(400,limit//3))+"\n"
        previews.append(header+"\n"+preview+"\n")
        dump(out/"receipts.json",receipts)
    (out/"preview.md").write_text("\n".join(previews),encoding="utf-8")
    return 0 if all(r["status"]=="ok" for r in receipts) else 1

if __name__=="__main__":
    try:
        if sys.argv[1]=="parse":
            dump(Path(sys.argv[2]),parse(sys.stdin.read()))
        elif sys.argv[1]=="run":
            plan=json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
            sys.exit(execute(plan,sys.argv[3],sys.argv[4],Path(sys.argv[5]),Path(sys.argv[6])))
        else:
            raise ValueError("Unknown request helper mode")
    except (ValueError,OSError,KeyError) as e:
        print("CodeGraph request failed: "+str(e),file=sys.stderr)
        sys.exit(1)
