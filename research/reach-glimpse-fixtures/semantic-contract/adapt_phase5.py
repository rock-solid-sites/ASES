"""Adapt retained Phase 5 evidence without promoting candidate flows or effects to proofs."""
import hashlib,json,pathlib,re,sys,zipfile
from validate import validate
REVISION="7d0f121765fc8d5ec7cd55cd137856a86259975d"
ARCHIVE="f30ac614538d00467dd15fde2372dcc80863477036f508b00845b4c0d3c5a037"
def convert(path):
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()!=ARCHIVE:
        raise ValueError("archive identity")
    with zipfile.ZipFile(path) as z:
        data=json.loads(z.read("flow-and-effects.json"))
        rows=[]
        def read(file): return z.read("source/src/"+file)
        def ev(file,start,end,method):
            if not 0<=start<end<=len(read(file)): raise ValueError("span outside source")
            read(file)[start:end].decode("utf-8")
            return {"file":file,"start_byte":start,"end_byte":end,"method":method}
        def lineev(file,line,method):
            lines=read(file).splitlines(keepends=True)
            start=sum(map(len,lines[:line-1]))
            return ev(file,start,start+len(lines[line-1].rstrip(b"\r\n")),method)
        for row in data["flows"]:
            match=re.fullmatch(r"\{:span, (\d+), (\d+)\}",row["call_span"])
            if not match: raise ValueError("unexpected call span")
            start,end=map(int,match.groups())
            if not read("flow_cases.gleam")[start:end].startswith(b"invoke("):
                raise ValueError("call source mismatch")
            c=row["candidate"]; kind=c["kind"]
            src=f"flow_cases:{row['caller']}@{start}"
            item={"from":src,"evidence":[ev("flow_cases.gleam",start,end,"glance_argument_flow")]}
            if kind=="named_function_candidate":
                item.update(kind="candidate_target",status="candidate",to=f"{c['module']}:{c['name']}")
            elif kind=="closure_candidate":
                item.update(kind="candidate_target",status="candidate",to=f"flow_cases.gleam@{c['start']}:{c['end']}")
                item["evidence"].append(ev("flow_cases.gleam",c["start"],c["end"],"glance_closure_span"))
            elif kind=="unknown_parameter":
                item.update(kind="unknown_target",status="unresolved",to=None,assumptions=["open public caller universe"])
            else: raise ValueError("unsupported flow class")
            rows.append(item)
        for b in data["foreign_bindings"]:
            attr=f'@external({b["target"]}, "{b["native_module"]}", "{b["native_function"]}")'.encode()
            raw=read("actor_cross.gleam")
            if raw.count(attr)!=1: raise ValueError("foreign declaration source mismatch")
            start=raw.index(attr)
            rows.append({"kind":"foreign_binding","status":"observed","from":b["gleam"],"to":f'{b["target"]}:{b["native_module"]}:{b["native_function"]}/{b["arity"]}',"evidence":[ev("actor_cross.gleam",start,start+len(attr),"glance_external_attribute")]})
        for n in data["native_operations"]:
            line=int(n["line"])
            evidence=lineev("cross_ffi.erl",line,"erlang_epp_abstract_form")
            raw=read("cross_ffi.erl")[evidence["start_byte"]:evidence["end_byte"]]
            token={"spawn":b"spawn","send":b"!","receive":b"receive"}[n["kind"]]
            if token not in raw: raise ValueError("native operation source mismatch")
            rows.append({"kind":"effect_operation","status":"observed","from":"erlang:cross_ffi:"+n["owner"],"to":f'operation:{n["kind"]}@{line}',"resource":None,"evidence":[evidence],"assumptions":["resource identity and communication pairing not established"]})
        return validate({"schema":"ases-semantic-relationships-v0.1","source":{"revision":REVISION,"root":"research/reach-glimpse-fixtures/phase5/qualified.zip!/source/src","target":"erlang"},"provider":{"name":"glance+erlang-epp","version":"glance a35f96711945b6541fc476ad13bed18428d0374e; OTP 28"},"coverage":{"scope":"phase 5 bounded forwarding and foreign operation sites","complete":False,"limitations":data["limitations"]+["archive sha256 "+ARCHIVE]},"relationships":rows})
if __name__=="__main__":
    print(json.dumps(convert(sys.argv[1]),indent=2))

