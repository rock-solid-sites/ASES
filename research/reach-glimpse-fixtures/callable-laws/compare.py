import pathlib,json,sys
out=pathlib.Path(sys.argv[1]);r=json.loads((out/"flow.json").read_text())
expected={"branch_two":{"left/1","right/1"},"branch_same":{"left/1"},"shadow":{"right/1"},"capture":{"left/1","right/1"},"unknown":{"unknown"},"branch_unknown":{"left/1","unknown"},"forward":{"left/1","right/1"},"returned":{"left/1","right/1"}}
report={}
for n,targets in expected.items():
    sites=r[n]["dynamic"]
    actual={t for s in sites for t in s["targets"] if not t.startswith("closure@")}
    assert actual==targets,(n,actual,sites)
    report[n]={"candidate_targets":sorted(actual),"unknown":"unknown" in actual,"dynamic_sites":len(sites),"closure_invocations":sum(any(t.startswith("closure@") for t in s["targets"]) for s in sites)}
    # A single set member is a unique candidate under this abstraction, not a
    # proof that an invocation happens on every execution.
assert report["capture"]["closure_invocations"]==1
(out/"flow-comparison.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
