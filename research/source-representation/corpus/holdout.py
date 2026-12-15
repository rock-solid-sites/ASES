import argparse,json,pathlib,sys,time,tempfile
import run
from run import covers,dump,sha
from reproject_v2 import render
P=pathlib.Path
HERE=P(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument("--case",required=True);p.add_argument("--worker",required=True);p.add_argument("--out",required=True);a=p.parse_args()
    original=run.HERE
    with tempfile.TemporaryDirectory() as tmp:
        temp=P(tmp);(temp/"wave1.json").write_bytes((HERE/"holdout.json").read_bytes())
        run.HERE=temp
        sys.argv=["run.py","--case",a.case,"--worker",a.worker,"--out",a.out]
        try:run.main()
        finally:run.HERE=original
    o=P(a.out);c=next(x for x in json.loads((HERE/"holdout.json").read_text()) if x["id"]==a.case)
    raw=(o/"source.txt").read_bytes();old=json.loads((o/"answer.json").read_text());assert sha(raw)==old["sha256"]
    result=json.loads((o/"result.json").read_text());lines=raw.decode().splitlines()
    packet={k:v for k,v in old.items() if k not in ("spans","scope","limitations")}
    packet["scope"]={"total_lines":len(lines),"selected_lines":0,"complete":False}
    packet["limitations"]=["Lexical source evidence, not resolved semantics or execution.","Omissions are not absence evidence."]
    packet["selector"]="identifier-diverse-v2"
    t=time.perf_counter();data=render(packet,lines,c["terms"]);elapsed=time.perf_counter()-t
    for s in packet["spans"]:assert s["text"]=="\n".join(lines[s["start"]-1:s["end"]])
    (o/"answer-v2.json").write_bytes(data)
    result["source_view_v2"]={"bytes":len(data),"hits":covers("\n".join(s["text"] for s in packet["spans"]),c["checks"]),"selected_lines":packet["scope"]["selected_lines"],"complete":packet["scope"]["complete"],"seconds":elapsed}
    dump(o/"result.json",result);print(json.dumps(result))
if __name__=="__main__":main()
