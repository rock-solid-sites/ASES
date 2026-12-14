#!/usr/bin/env bash
set -euo pipefail
root="$PWD"
out="$root/native-results"
mkdir -p "$out"
worker=e1fc8ab27dad45d3fcd2b4269ce3db244454f034
git fetch --depth=1 origin "$worker"
git worktree add --detach "$RUNNER_TEMP/native-worker" "$worker"
w="$RUNNER_TEMP/native-worker"
export CODEGRAPH_BIN="$(bash "$w/.github/scripts/install-codegraph-release.sh" "$RUNNER_TEMP/native-engine" approved-digest-only)"
/usr/bin/time -f '%e %M' -o "$out/setup-metric.txt" bash research/source-representation/setup-native.sh "$RUNNER_TEMP/native-analyzer"
printf '%s\n' '{"repository":"gleam-lang/stdlib","revision":"38bd7a182af93976a206361a4bb752e9fa7e9427","intent":"call-sites","file":"src/gleam/option.gleam","max_bytes":8192}' > "$out/request.json"
python3 research/source-representation/console.py --request "$out/request.json" --worker "$w" --worker-revision "$worker" --archive "$out/graph.tar.gz" --analyzer "$RUNNER_TEMP/native-analyzer" --out "$out/console"
python3 - "$out" <<'PY'
import json,pathlib,sys
o=pathlib.Path(sys.argv[1]);read=lambda f:json.loads((o/"console"/"full"/f).read_text())
v=read("view.json");c=v["coverage"];s=v["groups"][1]["rows"]
assert c["native_modules"]>1 and c["native_codegraph_node_paths"]==[],c
assert any(x["from"]=="gleam/option:all_loop/2" and x["to"]=="gleam/option:reverse/1" for x in s),s
assert any(x["from"]=="gleam/option:values_loop/2" and x["to"]=="gleam/option:reverse/1" for x in s),s
assert any(x["site"]=="fun" and x["kind"]=="unknown_target" for x in s),s
assert not any(x["file"]=="gleam/option.gleam" for x in read("rejected-sites.json")),"selected source span rejected"
assert json.loads((o/"console/answer.json").read_text())["route"]=="reach-native+codegraph-coverage"
result={"coverage":{k:v for k,v in c.items() if k!="native_codegraph_node_paths"},"comparison":v["comparison"],"metrics":read("metrics.json"),"setup_seconds_rss":(o/"setup-metric.txt").read_text().strip(),"controls":{"source_named_calls":2,"dynamic_unknown":True,"native_codegraph_no_gleam_nodes":True,"selected_spans_valid":True}}
(o/"qualification.json").write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result,indent=2))
PY
