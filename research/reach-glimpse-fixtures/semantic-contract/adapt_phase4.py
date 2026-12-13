"""Read exact Phase 4 native evidence. Preserve declaration links without claiming call resolution."""
import hashlib,json,pathlib,re,sys,zipfile
from validate import validate
REVISION="726d65b75b6d480c4cbbadb5b7f8edb0221c4c05"
ARCHIVE="0916e005f42cbb494526c4f7046ae2c62495e16c978ff0b5df2202f447ed84f2"
def convert(path):
    data=pathlib.Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest()!=ARCHIVE: raise ValueError("archive identity")
    with zipfile.ZipFile(path) as z:
        rows=json.loads(z.read("native-bindings.json"))
        relationships=[]
        for r in rows:
            if "start" not in r or "end" not in r: continue
            raw=z.read("source/src/"+r["file"])
            start,end=r["start"],r["end"]
            if not (0<=start<end<=len(raw)): raise ValueError("invalid evidence span")
            if not raw[start:end].decode("utf-8").endswith(r["token"]): raise ValueError("token mismatch")
            evidence=[{"file":r["file"],"start_byte":start,"end_byte":end,"method":"gleam_lsp_definition"}]
            origin=r["file"]+":"+str(r.get("owner") or "module")+"@"+str(start)
            for found in r["found"]:
                dest=found["file"]
                if not dest.startswith("src/"): raise ValueError("unexpected external file")
                target=z.read("source/"+dest).decode("utf-8").splitlines()[found["line"]]
                if target!=found["text"]: raise ValueError("definition source mismatch")
                # Preserve compiler declaration location, not a runtime call.
                target_id=dest[4:]+":"+str(found["line"])+":"+str(found["range"]["start"]["character"])
                relationships.append({"kind":"reference","from":origin,"to":target_id,"status":"observed","evidence":evidence})
            if r["kind"]=="call_target":
                # Every invocation needs separate classification; even a declaration
                # link is not sufficient to establish dynamic or constructor calls.
                relationships.append({"kind":"unknown_target","from":origin,"to":None,"status":"unresolved","evidence":evidence,"assumptions":["invocation classification not performed by this adapter"]})
    packet={"schema":"ases-semantic-relationships-v0.1","source":{"revision":REVISION,"root":"research/reach-glimpse-fixtures/phase4/qualified.zip!/source/src","target":"erlang"},"provider":{"name":"gleam-lsp+glance","version":"gleam 1.19.2; glance a35f96711945b6541fc476ad13bed18428d0374e"},"coverage":{"scope":"phase 4 AST-enumerated native definition sites","complete":False,"limitations":["candidate AST enumeration not exhaustive","11 no-definition sites retained in raw evidence","invocation classification intentionally not performed","archive sha256 "+ARCHIVE]},"relationships":relationships}
    return validate(packet)
if __name__=="__main__":
    p=convert(sys.argv[1]); print(json.dumps(p,indent=2))

