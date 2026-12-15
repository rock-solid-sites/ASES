"""Prepare exact source, independent frozen controls and measured generic admission."""
import ast,copy,hashlib,json,os,pathlib,subprocess,sys,time
from literal_applicability import Module,Abstain,parse_call,evaluate,digest
P=pathlib.Path;HERE=P(__file__).resolve().parent
SPEC=json.loads((HERE/"applicability-history-cases.json").read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(repo,rev,path,root):
    env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GIT_CONFIG_GLOBAL="/dev/null",GIT_CONFIG_SYSTEM="/dev/null")
    def git(*a):return subprocess.check_output(["git",*map(str,a)],env=env,stderr=subprocess.DEVNULL)
    git("init","-q","--bare",root);git("-C",root,"-c","credential.helper=","fetch","--depth=1","--no-tags","--filter=blob:none","https://github.com/"+repo+".git",rev)
    assert git("-C",root,"rev-parse","FETCH_HEAD").decode().strip()==rev
    row=git("-C",root,"ls-tree","-l",rev,"--",path).decode().strip()
    m,p=row.split("\t",1);mode,kind,oid,size=m.split()
    assert p==path and mode in ("100644","100755") and kind=="blob"
    b=git("-C",root,"cat-file","blob",oid);assert len(b)==int(size) and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==oid
    return b,oid
def control():
    def admit(src,fn="f"):return Module(src).admit(fn)
    negatives=[
      ("hidden_branch","def f(x):\n if x: return 1\n return open('x')"),
      ("loop","def f(x):\n for i in x: return i\n return 0"),
      ("decorator","@other\ndef f(x): return x"),
      ("rebind","def f(x): return x\nf=7"),
      ("builtin_shadow","len=7\ndef f(x): return len(x)"),
      ("external_global","import math\ndef f(x): return math.floor(x)"),
      ("recursion","def f(x): return f(x)"),
      ("global_write","A=1\ndef g():\n global A\n A=2\ndef f(x): return A+x"),
      ("listcomp","def f(x): return [a for a in x]"),
    ]
    rows=[]
    for label,src in negatives:
        try:admit(src)
        except Abstain as ex:rows.append({"name":label,"rejected":True,"reason":str(ex)})
        else:raise AssertionError(label+" admitted")
    for s in ["A: f(g())","A: f(*[1])","A: a.f(1)"]:
        try:parse_call(s)
        except Abstain as ex:rows.append({"name":s,"rejected":True,"reason":str(ex)})
        else:raise AssertionError(s)
    a=admit("A=4\ndef f(x): return (x+A-1)//A")
    b=admit("A=4\ndef other(): return 7\ndef f(x): return (x+A-1)//A")
    c=admit("A=5\ndef f(x): return (x+A-1)//A")
    d=admit("A=4\ndef f(x): return (x+A-1)//A+1")
    assert a["id"]==b["id"]!=c["id"] and a["id"]!=d["id"]
    assert evaluate(a,"f",[9],{})[0]==3 and evaluate(c,"f",[9],{})[0]==2
    for text in ["def f(x): return 1//x","def f(x): return x[10]"]:
        try:evaluate(admit(text),"f",[0] if "//" in text else ["a"],{})
        except Abstain as ex:rows.append({"name":"value-error","rejected":True,"reason":str(ex)})
        else:raise AssertionError(text)
    # A global referenced by a helper must not accidentally satisfy an uninitialized local.
    src="A=3\ndef helper(): return A\ndef f(x):\n if x: A=7\n return helper()+A"
    try:evaluate(admit(src),"f",[False],{})
    except Abstain as ex:rows.append({"name":"uninitialized_local","rejected":True,"reason":str(ex)})
    else:raise AssertionError("uninitialized local resolved as global")
    try:admit("A=[1]\ndef f(x): return A[0]")
    except Abstain as ex:rows.append({"name":"mutable_global","rejected":True,"reason":str(ex)})
    else:raise AssertionError("mutable global admitted")
    return {"negative_controls":rows,"unrelated_definition_identity":True,"changed_constant_invalidates":True,"changed_function_invalidates":True}
def spans(text,symbols):
    # Named source scope is supplied by the task; discover referenced declarations
    # conservatively, include their source not a speculative behavioral summary.
    nodes={}
    from literal_applicability import ident
    for n in ast.parse(text).body:
        k=ident(n)
        if k:nodes.setdefault(k,[]).append(n)
    selected=set();pending=list(symbols)
    while pending:
        k=pending.pop(0)
        if k in selected or k not in nodes:continue
        selected.add(k)
        for n in nodes[k]:
            for a in ast.walk(n):
                if isinstance(a,ast.Name) and a.id in nodes and a.id not in selected:pending.append(a.id)
    out=[]
    lines=text.splitlines()
    for a,b in sorted({(min([n.lineno]+[d.lineno for d in getattr(n,"decorator_list",[])]),n.end_lineno) for k in selected for n in nodes[k]}):
        out.append("SPAN "+str(a)+"-"+str(b)+"\n"+"\n".join(f"{i}\t{lines[i-1]}" for i in range(a,b+1)))
    return "\n".join(out)
def main():
    import shutil
    o=P(sys.argv[1]).resolve();o.mkdir(parents=True,exist_ok=False)
    tests=control();records=[];files=[];costs=[]
    for h in SPEC["histories"]:
        hid=h["id"];texts=[];hashes=[]
        for j,rev in enumerate(h["revisions"]):
            start=time.perf_counter_ns();d=o/("tmp-"+hid+"-"+str(j))
            raw,oid=fetch(h["repo"],rev,h["path"],d);shutil.rmtree(d)
            s=raw.decode();hashes.append(sha(raw));texts.append(s)
            name=f"{hid}-{j}.py.txt";(o/name).write_bytes(raw)
            files.append({"history":hid,"revision":rev,"path":h["path"],"file":name,"sha256":hashes[-1],"git_blob":oid,"bytes":len(raw),"acquisition_ns":time.perf_counter_ns()-start})
        # Gate caches exact revision/file identity, and computed result keyed on
        # revalidated certificate + typed literal arguments (repr distinguishes tuples/lists).
        modules={};cache={};memo={};seen_cert={};stateless=[];tally={"parse":0,"admit":0,"eval":0,"parse_ns":0,"admit_ns":0,"eval_ns":0,"route_ns":0,"reused_results":0,"reused_certificates":0,"revalidated_identical_certificates":0}
        cold={"parse":0,"admit":0,"eval":0,"parse_ns":0,"admit_ns":0,"eval_ns":0}
        for t in h["tasks"]:
            j=t["rev"];text=texts[j];fhash=hashes[j];rev=h["revisions"][j];gold=t["gold"]
            route_start=time.perf_counter_ns();calls=[]
            for s in t["calls"]:calls.append(parse_call(s))
            tally["route_ns"]+=time.perf_counter_ns()-route_start
            def gate(use_cache):
                stat=tally if use_cache else cold
                values={};receipts=[]
                for label,name,args,kwargs in calls:
                    start=time.perf_counter_ns()
                    try:
                        if use_cache and fhash in modules:m=modules[fhash]
                        else:
                            tt=time.perf_counter_ns();m=Module(text);stat["parse"]+=1;stat["parse_ns"]+=time.perf_counter_ns()-tt
                            if use_cache:modules[fhash]=m
                        key=(fhash,name)
                        hit=use_cache and key in cache
                        if hit:
                            cert=cache[key];stat["reused_certificates"]+=1
                            if isinstance(cert,str):raise Abstain(cert)
                        else:
                            tt=time.perf_counter_ns()
                            try:cert=m.admit(name)
                            except Abstain as ex:
                                if use_cache:cache[key]=str(ex)
                                raise
                            finally:stat["admit"]+=1;stat["admit_ns"]+=time.perf_counter_ns()-tt
                            if use_cache:
                                cache[key]=cert
                                if cert["id"] in seen_cert and seen_cert[cert["id"]]!=fhash:stat["revalidated_identical_certificates"]+=1
                                seen_cert[cert["id"]]=fhash
                        rk=(cert["id"],repr(args),repr(sorted(kwargs.items())))
                        reused=use_cache and rk in memo
                        if reused:result,trace=memo[rk];stat["reused_results"]+=1
                        else:
                            tt=time.perf_counter_ns()
                            try:result,trace=evaluate(cert,name,args,kwargs)
                            finally:stat["eval"]+=1;stat["eval_ns"]+=time.perf_counter_ns()-tt
                            if use_cache:memo[rk]=(result,trace)
                        values[label]=result
                        receipts.append({"label":label,"function":name,"status":"admitted","certificate":cert["id"],"certificate_description":cert["description"],"file_hash":fhash,"certificate_hit":bool(hit),"result_hit":bool(reused),"trace":trace,"elapsed_ns":time.perf_counter_ns()-start})
                    except Abstain as ex:receipts.append({"label":label,"function":name,"status":"abstain","reason":str(ex),"elapsed_ns":time.perf_counter_ns()-start})
                return values,receipts
            values,receipts=gate(True);fresh,fr=gate(False)
            assert values==fresh and all(type(values[k]) is type(gold[k]) and values[k]==gold[k] for k in values),(hid,t["id"],values,gold)
            stateless.append({"task":t["id"],"values":fresh,"receipts":fr})
            closed=bool(calls) and len(values)==len(calls)
            evidence=f"Repository {h['repo']}@{rev}\nFILE {h['path']} SHA256 {fhash}\n"+spans(text,t["symbols"])
            if "compare" in t:
                old=t["compare"];evidence+=f"\n\nOLD revision {h['revisions'][old]} SHA256 {hashes[old]}\n"+spans(texts[old],t["symbols"])
            question=t["query"]+("\n"+"\n".join(t["calls"]) if calls else "")
            prompt=question+"\n\n"+evidence
            records.append({**t,"history":hid,"key":hid+"--"+t["id"],"revision":rev,"file_hash":fhash,"prompt":prompt,"admitted_values":values,"closed":closed,"receipts":receipts,"stateless_values":fresh,"prompt_bytes":len(prompt.encode()),"routing":"literal-call-contract" if calls else "explanation-no-gate"})
        costs.append({"history":hid,"cached":tally,"stateless":cold,"stateless_receipts":stateless})
    out={"spec":SPEC,"source_files":files,"tasks":records,"controls":tests,"costs":costs}
    (o/"prepared.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print(json.dumps({"tasks":[{"key":r["key"],"admitted":r["closed"],"values":len(r["admitted_values"]),"abstentions":[x["reason"] for x in r["receipts"] if x["status"]=="abstain"]} for r in records],"costs":[{k:c[k] for k in ("history","cached","stateless")} for c in costs],"controls":tests},ensure_ascii=False))
if __name__=="__main__":main()
