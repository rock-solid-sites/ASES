"""Recheck failed harness control using retained, independently digest-verified extraction."""
import json,pathlib,zipfile,hashlib,sys,subprocess,tempfile
from represent import check,sha
P=pathlib.Path
here=P(__file__).resolve().parent
o=P(sys.argv[1]);o.mkdir(parents=True,exist_ok=False)
native=here/"evidence/native-49422618950.zip"
front=here/"evidence/console-49422480581.zip"
def verified(path,d):
    check(sha(path.read_bytes())==d,"archive digest mismatch")
    return zipfile.ZipFile(path)
with verified(native,"1fd7616ea82110c2d9e0e91b6adbc9ff0d0d3ed59c3ed08a6718f76ecefd0191") as z:
    read=lambda p:json.loads(z.read("console/full/"+p))
    v=read("view.json");c=v["coverage"];s=v["groups"][1]["rows"]
    check(c["native_modules"]==19 and c["native_codegraph_node_paths"]==[] and c["native_sites"]==939,"coverage mismatch")
    check(c["rejected_sites"]==0 and read("rejected-sites.json")==[],"rejected sites")
    raw=subprocess.check_output(["curl","-fsSL","https://raw.githubusercontent.com/gleam-lang/stdlib/38bd7a182af93976a206361a4bb752e9fa7e9427/src/gleam/option.gleam"])
    check(sha(raw)==read("inventory.json")["gleam/option.gleam"]=="c4262367b1dae88ba87f978496439f84d00a3f1adc00e5d92a4dad757c9cf6f6","source digest mismatch")
    lines=raw.decode().splitlines()
    for owner,line in (("all_loop",44),("values_loop",322)):
        check("reverse(" in lines[line-1],"independent source control")
        check(any(x["from"]=="gleam/option:"+owner+"/2" and x["to"]=="gleam/option:reverse/1" and x["line"]==line for x in s),"native named call missing")
    for line in (190,248):
        check("fun(" in lines[line-1],"independent callback source control")
        check(any(x["site"]=="fun" and x["kind"]=="unknown_target" and x["line"]==line for x in s),"callback unknown missing")
    ans=json.loads(z.read("console/answer.json"));check(ans["route"]=="reach-native+codegraph-coverage","wrong route")
    result={"source":v["source"],"native_modules":c["native_modules"],"native_sites":c["native_sites"],"rejected_sites":c["rejected_sites"],"codegraph_native_gleam_paths":0,"selected":v["comparison"],"metrics":read("metrics.json"),"setup_seconds_rss":z.read("setup-metric.txt").decode().strip(),"controls":{"exact_source_hash":True,"named_call_controls":2,"callback_unknown_controls":2,"fresh_console_route":True},"prior_run":"49422618950","note":"Original extraction and CodeGraph export completed; original harness failed on wrong callback token f. This recheck verifies exact retained results without repeating extraction."}
with verified(front,"eafd41bb3787af8262f20025a7a6ef8dbaff9e9b81bc9e166ccf73a51c0b437f") as z:
    prior=o/"prior";prior.mkdir();(prior/"full").mkdir()
    for n in z.namelist():
        if not n.startswith("call/") or n.endswith("/"):continue
        rel=P(n.removeprefix("call/"));check(not rel.is_absolute() and ".." not in rel.parts,"unsafe retained member")
        path=prior/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(z.read(n))
    original_view=(prior/"full/view.json").read_bytes()
    r=json.loads(z.read("call/receipt.json"))["request"];r["max_rows"]=2;r["max_bytes"]=2048
    req=o/"request.json";req.write_text(json.dumps(r))
    args=[sys.executable,str(here/"reproject.py"),"--prior",str(prior),"--receipt-sha256",sha((prior/"receipt.json").read_bytes()),"--request",str(req),"--out",str(o/"projection")]
    subprocess.run(args,check=True)
    a=json.loads((o/"projection/answer.json").read_text())
    check(a["omitted_rows"]==42 and sum(len(g["rows"]) for g in a["groups"])==2,"projection coverage mismatch")
    check((o/"projection/answer.json").stat().st_size<=2048,"budget exceeded")
    check((o/"projection"/a["full_view"]).resolve()==(prior/"full/view.json").resolve(),"evidence path mismatch")
    # Negative controls: tampered receipt, changed query, changed full-view bytes.
    for label in ("receipt","scope","view"):
        if label=="receipt":bad=args.copy();bad[bad.index("--receipt-sha256")+1]="0"*64
        elif label=="scope":
            bad=args.copy();r["focus"]=["Parser.parse"];req.write_text(json.dumps(r))
        else:
            r["focus"]=json.loads((prior/"receipt.json").read_text())["request"]["focus"];req.write_text(json.dumps(r));(prior/"full/view.json").write_text("{}");bad=args.copy()
        bad[bad.index("--out")+1]=str(o/("bad-"+label))
        check(subprocess.run(bad,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode!=0,"accepted bad "+label)
    (prior/"full/view.json").write_bytes(original_view)
    check(sha(original_view)==json.loads((prior/"receipt.json").read_text())["full_view_sha256"],"restored evidence mismatch")
    result["projection_reuse"]={"extractors_invoked":0,"omitted_rows":a["omitted_rows"],"bytes":(o/"projection/answer.json").stat().st_size,"negative_controls":3}
(o/"qualification.json").write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result,indent=2))
