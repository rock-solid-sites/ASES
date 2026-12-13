import json, pathlib, subprocess, sys, time, threading, queue
root=pathlib.Path("fixture").resolve()
source=root/"src/fixture.gleam"
lines=source.read_text().splitlines()
sites=[
 ("alias", "l.value(x)", "value", "left.gleam", "pub fn value"),
 ("unqualified", "{ other_value(x) }", "other_value", "right.gleam", "pub fn value"),
 ("shadow", "  other_value(x)", "other_value", "fixture.gleam", "let other_value"),
 ("parameter", "{ f(x) }", "f", "fixture.gleam", "pub fn indirect"),
 ("closure", "l.value(x + y)", "value", "left.gleam", "pub fn value"),
 ("function_value", "indirect(l.value, x)", "value", "left.gleam", "pub fn value"),
 ("local", "indirect(l.value, x)", "indirect", "fixture.gleam", "pub fn indirect"),
 ("ffi_put", "ffi.put(x)", "put", "ffi.gleam", "pub fn put"),
 ("ffi_get", "ffi.get()", "get", "ffi.gleam", "pub fn get"),
]
p=subprocess.Popen(["gleam","lsp"],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open("results/lsp-stderr.log","wb"))
q=queue.Queue()
trace=[]
def read():
    try:
        while True:
            headers={}
            while True:
                line=p.stdout.readline()
                if not line: return
                if line in (b"\r\n",b"\n"): break
                k,v=line.decode().split(":",1);headers[k.lower()]=v.strip()
            obj=json.loads(p.stdout.read(int(headers["content-length"])))
            q.put(obj)
    finally:q.put(None)
threading.Thread(target=read,daemon=True).start()
def send(obj):
    trace.append({"sent":obj})
    b=json.dumps(obj).encode()
    p.stdin.write(("Content-Length: %d\r\n\r\n"%len(b)).encode()+b);p.stdin.flush()
def wait(i):
    end=time.monotonic()+90
    while True:
        msg=q.get(timeout=max(0.1,end-time.monotonic()))
        if msg is None: raise RuntimeError("LSP exited")
        trace.append({"received":msg})
        if msg.get("id")==i and ("result" in msg or "error" in msg):return msg
        if "method" in msg and "id" in msg:
            send({"jsonrpc":"2.0","id":msg["id"],"result":None})
def request(i,method,params):
    send({"jsonrpc":"2.0","id":i,"method":method,"params":params});return wait(i)
def notify(method,params):send({"jsonrpc":"2.0","method":method,"params":params})
rows=[]
try:
    init=request(1,"initialize",{"processId":None,"rootUri":root.as_uri(),"capabilities":{},"workspaceFolders":[{"uri":root.as_uri(),"name":"fixture"}]})
    notify("initialized",{})
    for f in sorted((root/"src").glob("*.gleam")):
        notify("textDocument/didOpen",{"textDocument":{"uri":f.as_uri(),"languageId":"gleam","version":1,"text":f.read_text()}})
    for i,(name,needle,token,dest,decl) in enumerate(sites,2):
        matches=[(n,line.index(needle)+needle.index(token)) for n,line in enumerate(lines) if needle in line]
        assert len(matches)==1,(name,matches)
        line,col=matches[0]
        msg=request(i,"textDocument/definition",{"textDocument":{"uri":source.as_uri()},"position":{"line":line,"character":col}})
        result=msg.get("result")
        locs=result if isinstance(result,list) else [result] if result else []
        found=[]
        for loc in locs:
            if not isinstance(loc,dict):continue
            uri=loc.get("uri") or loc.get("targetUri")
            rg=loc.get("range") or loc.get("targetSelectionRange")
            if not uri or not rg:continue
            from urllib.parse import urlparse,unquote
            f=pathlib.Path(unquote(urlparse(uri).path))
            n=rg["start"]["line"]
            target_line=f.read_text().splitlines()[n] if f.exists() else ""
            found.append({"file":f.name,"line":n,"text":target_line,"range":rg})
        ok=any(f["file"]==dest and decl in f["text"] for f in found)
        rows.append({"site":name,"source_line":line,"source_col":col,"expected_file":dest,"expected_decl":decl,"found":found,"pass":ok,"response":msg})
    request(99,"shutdown",None)
    notify("exit",None)
finally:
    pathlib.Path("results/lsp-trace.json").write_text(json.dumps(trace,indent=2))
    pathlib.Path("results/native-bindings.json").write_text(json.dumps(rows,indent=2))
    p.terminate()
print(json.dumps([{k:v for k,v in row.items() if k in ["site","pass","found"]} for row in rows],indent=2))
assert len(rows)==len(sites) and all(row["pass"] for row in rows)
