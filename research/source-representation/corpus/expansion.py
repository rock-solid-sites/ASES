"""Bounded delta expansion over the existing verified EvidenceSession."""
import ast,copy,re,subprocess,os
from pathlib import Path
from fusion import encode,verify,contiguous
from evidence_session import EvidenceSession

def require(ok,reason):
    if not ok:raise ValueError(reason)
def declaration(path,lines,symbol):
    require(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",symbol),"use an exact unqualified declaration name")
    if path.endswith(".py"):
        try: tree=ast.parse("\n".join(lines))
        except SyntaxError:raise ValueError("Python syntax not supported; request explicit range")
        nodes=[n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.name==symbol]
        require(len(nodes)==1,"declaration absent or ambiguous; request explicit range")
        n=nodes[0];return min([n.lineno]+[x.lineno for x in n.decorator_list]),n.end_lineno
    if path.endswith(".go"):
        helper=Path(__file__).with_name("definition.go")
        env=dict(os.environ,GOTOOLCHAIN="local",GO111MODULE="off",GOWORK="off",GOPROXY="off",GOSUMDB="off")
        p=subprocess.run(["go","run",str(helper),symbol],input="\n".join(lines).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=90)
        require(p.returncode==0,"Go declaration absent, ambiguous or parser unavailable; request explicit range")
        a,b=map(int,p.stdout.split());return a,b
    raise ValueError("symbol expansion supports Python and Go only; request explicit range")
def coverage(packet):
    return {"complete_repository":False,"eligible_files":packet["scope"]["eligible_files"],"files":[{"path":r["path"],"sha256":r["sha256"],"status":"complete" if r["complete"] else "partial","total_lines":r["total_lines"],"ranges":[[s["start"],s["end"]] for s in r["spans"]]} for r in packet["source"]],"omitted_candidates":[{"path":p,"reason":"not selected in compact packet"} for p in packet["omitted_candidates"]]}
def expand(packet,store,selector,budget):
    require(budget in (8192,16384,32768),"unsupported budget")
    require(isinstance(selector,dict) and set(selector) in ({"path","start","end"},{"path","symbol"},{"path","file"}),"invalid selector")
    path=selector["path"]
    session=EvidenceSession(packet,store,max_bytes=budget,max_requests=4)
    require(isinstance(path,str) and path in session.allowed and path in session.files,"path outside original evidence candidates; use a separate scoped examination")
    f=session.files[path];lines=f["lines"]
    if "symbol" in selector:a,b=declaration(path,lines,selector["symbol"])
    elif "file" in selector:
        require(selector["file"] is True,"file selector must be true");a,b=1,len(lines)
    else:a,b=selector["start"],selector["end"]
    require(type(a) is int and type(b) is int and 1<=a<=b<=len(lines),"invalid source range")
    require(b-a+1<=160,"requested definition/file exceeds 160 lines; request an explicit smaller range")
    old=next((r for r in packet["source"] if r["path"]==path),None)
    covered={i for s in old["spans"] for i in range(s["start"]-1,s["end"])} if old else set()
    new=set(range(a-1,b))-covered
    # The qualified session enforces exact ranges in 40-line chunks.
    ranges=[{"path":path,"start":i,"end":min(b,i+39)} for i in range(a,b+1,40)]
    for i in range(0,len(ranges),2):session.expand(ranges[i:i+2])
    verify(session.packet,session.files)
    spans=contiguous(lines,new)
    result={"verified":True,"status":"expanded" if new else "unchanged","repository":packet["repository"],"revision":packet["revision"],"coverage":"partial repository","path":path,"file_sha256":f["sha256"],"total_lines":len(lines),"requested_range":[a,b],"added_lines":len(new),"spans":spans,"already_delivered_lines":b-a+1-len(new),"complete_requested_range":True,"evidence_rule":"Only numbered spans are source evidence; previously delivered lines remain in parent packet. Unread source is unknown."}
    require(len(encode(result))<=budget,"expansion result exceeds budget; request smaller range")
    require(len(encode(session.packet))<=65536,"cumulative evidence cap; start a new focused examination")
    return result,session.packet
