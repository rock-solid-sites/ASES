"""Select exact prior fixtures and new discriminators for representation normalization."""
import pathlib,json,zipfile,hashlib,sys
base=pathlib.Path(__file__).resolve().parents[1];root,out=map(pathlib.Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
def get(name,digest):
    p=base/"extracted-frontier/evidence"/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
    with zipfile.ZipFile(p) as z:return json.loads(z.read("variants.json"))
old=get("qualified.zip","90d034036da01c732e793d2fd1251eb682f5a5f4595b054eb78ef04b263d40ea")
follow=get("followup.zip","860ff6e2c5de82f528743cfae3aa00508cee83d7363203734dba509bb235dc7f")
orig=old["original"]
def edit(file,a,b,d=orig):
    d=d.copy();assert d[file].count(a)==1,(file,a);d[file]=d[file].replace(a,b);return d
cases={"original":orig,"alias":follow["corrected_alias"],"type_alpha":old["type_declaration"],"function_value":follow["function_value"],
"copy_chain":edit("probe.gleam","  option.then(o, f)","  let g = option.then\n  let h = g\n  h(o, f)"),
"shadow":edit("probe.gleam","  option.then(o, f)","  let g = option.then\n  let g = fn(o, f) { case o { Some(x) -> { let _ = f(x) f(x) } None -> None } }\n  g(o, f)"),
"duplicate":edit("probe.gleam","  option.then(o, f)","  let g = option.then\n  let _ = g(o, f)\n  g(o, f)"),
"helper_change":old["helper_body_change"],"partial":old["partial_callback"],"target":old["target_attribute"],
"unused_client":follow["unrelated_client"]}
# Valid retargeting to a different declaration with the same name.
retarget=edit("probe.gleam","  option.then(o, f)","  other.then(o, f)")
retarget["probe.gleam"]="import other\n"+retarget["probe.gleam"]
retarget["other.gleam"]="import gleam/option.{type Option, Some, None}\npub fn then(o: Option(a), f: fn(a) -> Option(b)) -> Option(b) { case o { Some(x) -> { let _ = f(x) f(x) } None -> None } }\n"
cases["retarget"]=retarget
for n,d in cases.items():
    p=root/n;(p/"src").mkdir(parents=True,exist_ok=True);(p/"gleam.toml").write_text('name = "probe"\nversion = "0.0.0"\n')
    for f,s in d.items():
        q=p/"src"/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(s)
(out/"variants.json").write_text(json.dumps(cases,indent=2))
(out/"inventories.json").write_text(json.dumps({n:{f:hashlib.sha256(s.encode()).hexdigest() for f,s in d.items()} for n,d in cases.items()},indent=2))
