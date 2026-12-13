"""Specific traced actor model; preserve run-local identity and correlation."""
import hashlib,json,pathlib,re,sys,zipfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"semantic-contract"))
from validate import validate
BASE=pathlib.Path(__file__).resolve().parent.parent
ORIGIN="f30ac614538d00467dd15fde2372dcc80863477036f508b00845b4c0d3c5a037"
TRACE="df60e8020c99495354cddfe17cac0b5b5df2b64417a70866a4b3402ad1fedf67"
PID=r"<\d+\.\d+\.\d+>"
REF=r"#Ref<[\d.]+>"
def checked(p,d):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==d
    return zipfile.ZipFile(p)
def reconstruct(text):
    header=re.search(r"actor_a=("+PID+r") actor_b=("+PID+r") alias=("+PID+r") requests=(\d+) events=(\d+)",text)
    assert header and "RESOURCE_CONTROLS_PASS" in text
    a,b,alias,n,events=header.groups()
    assert a!=b and alias==a
    s=re.sub(r"\s+","",text.split("TRACE ",1)[1].split("RESOURCE_CONTROLS_PASS",1)[0])
    # Match exactly the put/get/reply forms; delivery-marker trace events are outside the resource model.
    put_send=re.findall(r"\{trace,("+PID+r"),send,\{put,(-?\d+)\},("+PID+r")\}",s)
    put_recv=re.findall(r"\{trace,("+PID+r"),'receive',\{put,(-?\d+)\}\}",s)
    assert sorted((p,v) for _,v,p in put_send)==sorted(put_recv)
    get_send=re.findall(r"\{trace,("+PID+r"),send,\{get,("+PID+r"),("+REF+r")\},("+PID+r")\}",s)
    get_recv=re.findall(r"\{trace,("+PID+r"),'receive',\{get,("+PID+r"),("+REF+r")\}\}",s)
    replies=re.findall(r"\{trace,("+PID+r"),send,\{("+REF+r"),(-?\d+)\},("+PID+r")\}",s)
    reply_recv=re.findall(r"\{trace,("+PID+r"),'receive',\{("+REF+r"),(-?\d+)\}\}",s)
    assert int(n)==len(get_send)==len(get_recv)==len(replies)==len(reply_recv)==8
    assert all(c==f for c,f,_,_ in get_send)
    assert sorted((p,c,r) for c,_,r,p in get_send)==sorted(get_recv)
    assert len({r for _,_,r,_ in get_send})==8
    assert sorted((c,r,v) for _,r,v,c in replies)==sorted(reply_recv)
    answer={(p,r,c):int(v) for p,r,v,c in replies}
    assert set(answer)=={(p,r,c) for c,_,r,p in get_send}
    # Reconstruct each actor's local receive order. Global trace order is not used as a causal oracle.
    pattern=r"\{trace,("+PID+r"),'receive',\{(?:put,(-?\d+)|get,("+PID+r"),("+REF+r"))\}\}"
    state={a:(-1,None),b:(-1,None)}
    flows=[]; reads=[]; overwritten=[]
    for match in re.finditer(pattern,s):
        p,v,c,r=match.groups()
        assert p in state
        if v is not None:
            old=state[p][1]
            if old is not None:overwritten.append({"actor":p,"write":old})
            state[p]=(int(v),match.start())
        else:
            value,writer=state[p]
            assert answer[(p,r,c)]==value
            reads.append({"actor":p,"reference":r,"value":value,"read_event_offset":match.start()})
            if writer is not None:flows.append({"actor":p,"write_event_offset":writer,"read_event_offset":match.start(),"value":value,"reference":r})
            state[p]=(-1,None)
    assert sorted(f["value"] for f in flows)==[22,37,59]
    assert len(overwritten)==1 and len(reads)==8
    return {"run":"49110461542/resources","actors":{"a":a,"b":b,"alias":alias},"trace_events_reported":int(events),"matched_requests":8,"flows":flows,"reads":reads,"overwritten_writes":overwritten}
def main(out):
    with checked(BASE/"phase5/qualified.zip",ORIGIN) as o, checked(BASE/"three-track/evidence/resources.zip",TRACE) as z:
        text=z.read("native-trace.log").decode()
        receipt=reconstruct(text)
        # Synthetic negative mutations of the exact retained trace; no new runtime assertion.
        a,b=receipt["actors"]["a"],receipt["actors"]["b"]
        wrong=text.replace("{put,37},"+a+"}","{put,37},"+b+"}",1)
        # The native pretty-printer may place whitespace before the destination.
        if wrong==text:wrong=re.sub(r"(\{put,37\},\s*)"+re.escape(a),r"\g<1>"+b,text,count=1)
        assert wrong!=text
        try:reconstruct(wrong)
        except AssertionError:pass
        else:raise AssertionError("wrong destination accepted")
        wrong=re.sub(r"(#Ref<[\d.]+>,)37\}",r"\g<1>38}",text,count=1)
        assert wrong!=text
        try:reconstruct(wrong)
        except AssertionError:pass
        else:raise AssertionError("wrong reply accepted")
        source=o.read("source/src/cross_ffi.erl"); lines=source.splitlines(keepends=True)
        def ev(line,method):
            start=sum(map(len,lines[:line-1]));end=start+len(lines[line-1].rstrip(b"\r\n"))
            return {"file":"cross_ffi.erl","start_byte":start,"end_byte":end,"method":method}
        assert b"send_value(Pid,X)" in lines[3] and b"{put,X} -> loop(X)" in lines[10] and b"{get,From,Ref}" in lines[11]
        relationships=[]
        for f in receipt["flows"]:
            rid=receipt["run"]+":"+f["actor"]
            relationships.append({"kind":"effect_dependency","status":"verified","from":"cross_ffi:send_value/2@trace"+str(f["write_event_offset"]),"to":"cross_ffi:read_value/1@trace"+str(f["read_event_offset"]),"resource":rid,"evidence":[ev(4,"native_send_site"),ev(11,"actor_put_clause"),ev(12,"actor_get_clause")],"assumptions":["observed run only, not universal dependence","exact simple actor transition model; matched send/receive and request/reply","trace archive sha256 "+TRACE,"observed value "+str(f["value"]),"request reference "+f["reference"]]})
        packet=validate({"schema":"ases-semantic-relationships-v0.1","source":{"revision":"7d0f121765fc8d5ec7cd55cd137856a86259975d","root":"research/reach-glimpse-fixtures/phase5/qualified.zip!/source/src","target":"erlang"},"provider":{"name":"beam-trace-resource-model","version":"OTP 28; bounded trace reconstruction v0.1"},"coverage":{"scope":"three observed write-to-read value dependencies in one exact runtime trace","complete":False,"limitations":["run-local process identifiers","not universal static dependency or independence proof","overwritten writes and read-reset effects retained in receipt, not exhaustive relationship graph"]},"relationships":relationships})
        receipt["controls"]={"wrong_destination_rejected":True,"wrong_reply_rejected":True}
        receipt["trace_archive_sha256"]=TRACE
        out.mkdir(parents=True,exist_ok=True)
        (out/"resource-contract.json").write_text(json.dumps(packet,indent=2))
        (out/"resource-receipt.json").write_text(json.dumps(receipt,indent=2))
        print(json.dumps({"observed_flows":len(relationships),"correlated_reads":len(receipt["reads"]),"overwritten_writes":len(receipt["overwritten_writes"]),"controls":receipt["controls"]}))
if __name__=="__main__":main(pathlib.Path(sys.argv[1]))
