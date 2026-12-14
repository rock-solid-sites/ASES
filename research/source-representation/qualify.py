import json,pathlib,sys
out=pathlib.Path(sys.argv[1])
def read(p):return json.loads((out/p).read_text())
a,b=read("fresh/view.json"),read("restore/view.json")
assert a==b,"fresh/restore view mismatch"
assert read("fresh/semantic.json")==read("restore/semantic.json")
expected={("Parser.parse","Parser._do_parse"),("Parser._do_parse","Parser._parse"),("Parser._parse","Parser._expression"),("Parser._parse","Parser._current_token"),("Parser._parse","Parser._lookahead_token"),("Parser._expression","Parser._lookahead_token"),("Parser._expression","Parser._advance"),("Parser._expression","Parser._current_token"),("Parser._expression","Parser._error_led_token")}
assert expected<=set(map(tuple,a["comparison"]["candidate_pairs"])),a["comparison"]
sites=next(g["rows"] for g in a["groups"] if g["name"]=="Source call sites")
assert all(any(r["site"]==name and r["kind"]=="unknown_target" for r in sites) for name in ("nud_function","led","getattr"))
g=read("gleam/view.json")
assert g["comparison"]["generated_agreement"]==g["comparison"]["oracle_pairs"]==8
assert len(g["comparison"]["native_only"])==2 and g["comparison"]["dynamic_sites"]==2
c=read("gleam/fixture-counts.json")
assert c=={"binding_agrees":31,"explicit_unknown":8},c
result={"fresh":a["comparison"],"fresh_metrics":read("fresh/metrics.json"),"restore_metrics":read("restore/metrics.json"),"gleam":g["comparison"],"gleam_metrics":read("gleam/metrics.json"),"fixture":c,"controls":{"source_expected_candidate_pairs":len(expected),"dynamic_unknowns":3,"fresh_restore_view_equal":True,"native_generated_separate":True}}
(out/"qualification.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
