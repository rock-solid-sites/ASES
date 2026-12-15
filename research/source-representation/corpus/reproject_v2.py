"""Regression-only projection on exact retained source. No graph rebuilding or target execution."""
import argparse,collections,hashlib,json,pathlib,re,time,zipfile
from run import covers,sha,dump
P=pathlib.Path
HERE=P(__file__).resolve().parent
IDENT=re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
def spans_for(lines,chosen):
    spans=[]
    for i in sorted(chosen):
        if not spans or spans[-1]["end"]!=i:
            spans.append({"start":i+1,"end":i+1,"text":lines[i]})
        else:
            spans[-1]["end"]=i+1;spans[-1]["text"]+="\n"+lines[i]
    return spans
def render(packet,lines,terms,budget=8192):
    def encode():return json.dumps(packet,ensure_ascii=False,separators=(",",":")).encode()
    def apply(chosen):
        packet["spans"]=spans_for(lines,chosen)
        packet["scope"]["selected_lines"]=len(chosen)
        packet["scope"]["complete"]=len(chosen)==len(lines)
    # Prefer exact full file when the evidence packet fits, rather than inventing an omission.
    apply(set(range(len(lines))))
    if len(encode())<=budget:return encode()
    apply(set())
    terms=[t.casefold() for t in terms]
    features=[]
    for line in lines:
        f=set()
        folded=line.casefold()
        for t in terms:
            if t in folded:f.add("term:"+t)
        for token in IDENT.findall(line):
            t=token.casefold()
            if any(k in t for k in terms):f.add("id:"+t)
        features.append(f)
    freq=collections.Counter(f for row in features for f in row)
    chosen=set();seen=set()
    # Rank windows by new query terms, then rare distinct identifier variants, rather than
    # saturating the result with repeated common terms. Compare actual encoded bytes.
    while True:
        candidates=[]
        for i,f in enumerate(features):
            if not f or i in chosen:continue
            region=set(range(max(0,i-2),min(len(lines),i+3)))
            fresh=region-chosen
            all_features=set().union(*(features[j] for j in region))
            novel=all_features-seen
            term_gain=sum(k.startswith("term:") for k in novel)
            diversity=sum(1/freq[k] for k in novel if k.startswith("id:"))
            score=(term_gain,diversity,len(novel),len(f),-sum(len(lines[j].encode()) for j in fresh),-i)
            candidates.append((score,i,region,all_features))
        if not candidates:break
        added=False
        for _,i,region,fs in sorted(candidates,reverse=True):
            trial=chosen|region;apply(trial)
            if len(encode())<=budget:
                chosen=trial;seen|=fs;added=True;break
        if not added:break
    apply(chosen)
    assert len(encode())<=budget
    return encode()
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);a=p.parse_args()
    out=P(a.out);out.mkdir(parents=True,exist_ok=False)
    cases=json.loads((HERE/"wave1.json").read_text());results=[]
    manifest={}
    for line in (HERE/"evidence/artifacts.tsv").read_text().splitlines():
        i,h,n=line.split("\t");manifest[n]=h.removeprefix("sha256:")
    for c in cases:
        name="corpus-"+c["id"];archive=HERE/"evidence"/(name+".zip")
        assert sha(archive.read_bytes())==manifest[name],"archive mismatch"
        with zipfile.ZipFile(archive) as z:
            raw=z.read("source.txt");old=json.loads(z.read("answer.json"));result=json.loads(z.read("result.json"))
        assert sha(raw)==old["sha256"] and old["source"]==c["repo"]+"@"+c["rev"] and old["file"]==c["file"]
        lines=raw.decode().splitlines()
        packet={k:v for k,v in old.items() if k not in ("spans","scope","limitations")}
        packet["scope"]={"total_lines":len(lines),"selected_lines":0,"complete":False}
        packet["limitations"]=["Lexical source evidence, not resolved semantics or execution.","Omissions are not absence evidence."]
        packet["selector"]="identifier-diverse-v2"
        t=time.perf_counter()
        data=render(packet,lines,c["terms"])
        elapsed=time.perf_counter()-t
        hits=covers("\n".join(s["text"] for s in packet["spans"]),c["checks"])
        for s in packet["spans"]:assert s["text"]=="\n".join(lines[s["start"]-1:s["end"]])
        (out/(c["id"]+".json")).write_bytes(data)
        results.append({"id":c["id"],"source_sha256":sha(raw),"v1_hits":result["source_view"]["hits"],"v2_hits":hits,"total":len(c["checks"]),"v1_bytes":result["source_view"]["bytes"],"v2_bytes":len(data),"v2_lines":packet["scope"]["selected_lines"],"full_file":packet["scope"]["complete"],"seconds":elapsed})
    dump(out/"comparison.json",results)
    print(json.dumps(results))
    print("Regressions: ",[r["id"] for r in results if not set(r["v1_hits"])<=set(r["v2_hits"])])
if __name__=="__main__":main()
