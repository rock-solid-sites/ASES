"""Prepare new targeted controls using the archived source inventory."""
import pathlib,json,zipfile,hashlib,sys
base=pathlib.Path(__file__).resolve().parents[1];root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
arc=base/"extracted-frontier/evidence/qualified.zip"
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(arc.read_bytes())=="90d034036da01c732e793d2fd1251eb682f5a5f4595b054eb78ef04b263d40ea"
with zipfile.ZipFile(arc) as z:
    variants=json.loads(z.read("variants.json")); inventories=json.loads(z.read("source-inventories.json"))
    assert all({k:sha(v.encode()) for k,v in d.items()}==inventories[n] for n,d in variants.items())
original=variants["original"]
alias=variants["binding_alias"].copy()
alias["probe.gleam"]=alias["probe.gleam"].replace("import gleam/opt.","import gleam/option.")
assert "import gleam/option.{type Option, Some, None} as opt" in alias["probe.gleam"]
ref=original.copy()
ref["probe.gleam"]=ref["probe.gleam"].replace("  option.then(o, f)","  let g = option.then\n  g(o, f)")
assert ref!=original
extra=original.copy()
extra["probe.gleam"]+="\npub fn unrelated_client(x: a) -> a { x }\n"
cases={"corrected_alias":alias,"function_value":ref,"unrelated_client":extra}
for name,d in cases.items():
    p=root/name;(p/"src").mkdir(parents=True,exist_ok=True);(p/"gleam.toml").write_text('name = "probe"\nversion = "0.0.0"\n')
    for f,s in d.items():
        q=p/"src"/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(s)
(out/"source-inventories.json").write_text(json.dumps({k:{f:sha(s.encode()) for f,s in sorted(v.items())} for k,v in cases.items()},indent=2))
(out/"variants.json").write_text(json.dumps(cases,indent=2))
