"""Fresh edits of exact retained real module. No edit allowlist in analysis."""
import pathlib,json,zipfile,hashlib,sys
base=pathlib.Path(__file__).resolve().parents[1];root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
arc=base/"module-scale/evidence/verification.zip"
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(arc.read_bytes())=="49f369788aa4124607c15ca3f14a6e6a1c00ab93d8ecf99ad9402b9ff430f27f"
with zipfile.ZipFile(arc) as z:
    inv=json.loads(z.read("source-identities.json"))["inventories"]["baseline"]
    original={n.removeprefix("baseline-src/"):z.read(n).decode() for n in z.namelist() if n.startswith("baseline-src/") and not n.endswith("/")}
    assert all(sha(v.encode())==inv["src/"+k] for k,v in original.items())
mod="gleam/option.gleam";client="probe.gleam"
def edit(file,a,b):
    d=original.copy();assert d[file].count(a)==1,(file,a);d[file]=d[file].replace(a,b);return d
cases={"original":original,
       "new_comment":edit(mod,"pub type Option(a)","// New unrelated comment shifts all source spans.\npub type Option(a)"),
       "new_unrelated_function":dict(original,**{mod:original[mod]+"\npub fn identity_extra(x: a) -> a { x }\n"}),
       "unrelated_recursive":dict(original,**{mod:original[mod]+"\npub fn recursive_extra(n: Int) -> Int { case n { 0 -> 0 _ -> recursive_extra(n - 1) } }\n"}),
       "ffi_target_change":edit("probe_ffi.mjs","n++;return x;","n+=3;return x;"),
       "binding_alias":edit(client,"import gleam/option.{type Option, Some, None}","import gleam/option.{type Option, Some, None} as opt"),
       "target_attribute":edit(mod,"pub fn then(option:","@target(erlang)\npub fn then(option:"),
       "type_declaration":edit(mod,"pub type Option(a)","pub type Option(b)"),
       "partial_callback":edit(mod,"    Some(x) -> fun(x)\n    None -> None","    Some(_x) -> panic as \"changed behavior\"\n    None -> None"),
       "transitive_helper":edit(mod,"    Some(x) -> fun(x)\n    None -> None","    Some(x) -> invoke_extra(x, fun)\n    None -> None"),
       "new_invalid_module":dict(original,**{"bad.gleam":'pub fn bad() -> Int { "bad" }\n'}),
       "restore":original}
# Alias rename changes actual binding syntax but not the resolved module.
cases["binding_alias"][client]=cases["binding_alias"][client].replace("option.","opt.")
# Type-variable rename must consistently change payload declaration.
cases["type_declaration"][mod]=cases["type_declaration"][mod].replace("  Some(a)\n  None","  Some(b)\n  None",1)
cases["transitive_helper"][mod]+="\nfn invoke_extra(x: a, f: fn(a) -> Option(b)) -> Option(b) { f(x) }\n"
cases["helper_body_change"]=dict(cases["transitive_helper"])
cases["helper_body_change"][mod]=cases["helper_body_change"][mod].replace("{ f(x) }\n","{ let _ = f(x) f(x) }\n")
assert cases["helper_body_change"][mod]!=cases["transitive_helper"][mod]
for name,d in cases.items():
    p=root/name; (p/"src").mkdir(parents=True,exist_ok=True);(p/"gleam.toml").write_text('name = "probe"\nversion = "0.0.0"\n')
    for f,s in d.items():
        q=p/"src"/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(s)
(out/"source-inventories.json").write_text(json.dumps({k:{f:sha(s.encode()) for f,s in sorted(v.items())} for k,v in cases.items()},indent=2))
(out/"variants.json").write_text(json.dumps(cases,indent=2))
