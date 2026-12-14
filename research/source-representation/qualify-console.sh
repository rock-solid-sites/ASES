#!/usr/bin/env bash
set -euo pipefail
out="$PWD/console-results"
mkdir -p "$out"
worker=e1fc8ab27dad45d3fcd2b4269ce3db244454f034
git fetch --depth=1 origin "$worker"
git worktree add --detach "$RUNNER_TEMP/console-worker" "$worker"
w="$RUNNER_TEMP/console-worker"
export CODEGRAPH_BIN="$(bash "$w/.github/scripts/install-codegraph-release.sh" "$RUNNER_TEMP/console-engine" approved-digest-only)"
e=research/source-representation/evidence/qualification-49421811142.zip
printf '%s  %s\n' 04d45e109e8f6559ad42c9685d7a4053d9487758eaa34a213b0eeaf143f50663 "$e" | sha256sum -c -
unzip -p "$e" graph.tar.gz > "$out/graph.tar.gz"
digest="$(unzip -p "$e" fresh/view.json | jq -er .archive_sha256)"
printf '%s  %s\n' "$digest" "$out/graph.tar.gz" | sha256sum -c -
p=research/source-representation/console.py
printf '%s\n' '{"repository":"jmespath/jmespath.py","revision":"2812594e69d43098ef60f81f4efc404c071b0418","intent":"call-sites","file":"jmespath/parser.py","focus":["Parser.parse","Parser._do_parse","Parser._parse","Parser._expression"],"max_rows":60,"max_bytes":8192}' > "$out/call.json"
printf '%s\n' '{"repository":"jmespath/jmespath.py","revision":"2812594e69d43098ef60f81f4efc404c071b0418","intent":"structure","operations":[{"op":"query","symbol":"Parser","kind":"class"},{"op":"callees","symbol":"parse","file":"jmespath/parser.py","limit":100}],"max_rows":2,"max_bytes":4096}' > "$out/structure.json"
common=(--worker "$w" --worker-revision "$worker" --archive "$out/graph.tar.gz" --digest "$digest")
python3 "$p" "${common[@]}" --request "$out/call.json" --out "$out/call"
python3 "$p" "${common[@]}" --request "$out/structure.json" --out "$out/structure"
jq '.max_rows=2 | .max_bytes=2048' "$out/call.json" > "$out/bounded.json"
python3 "$p" "${common[@]}" --request "$out/bounded.json" --out "$out/bounded"
python3 - "$out" <<'PY'
import pathlib,json,sys
o=pathlib.Path(sys.argv[1])
read=lambda p:json.loads((o/p).read_text())
a=read("call/answer.json");b=read("structure/answer.json");c=read("bounded/answer.json")
assert a["route"]=="codegraph+python-ast" and b["route"]=="codegraph"
assert c["omitted_rows"]>0 and sum(len(g["rows"]) for g in c["groups"])<=2
assert all((o/k/"answer.json").stat().st_size<=limit for k,limit in (("call",8192),("structure",4096),("bounded",2048)))
assert read("call/full/view.json")==read("bounded/full/view.json")
result={"routes":[a["route"],b["route"]],"answers":{k:{"bytes":(o/k/"answer.json").stat().st_size,"omitted_rows":read(k+"/answer.json")["omitted_rows"],"full_view_retained":True} for k in ("call","structure","bounded")}}
(o/"qualification.json").write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result,indent=2))
PY
