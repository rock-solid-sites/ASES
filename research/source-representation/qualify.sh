#!/usr/bin/env bash
set -euo pipefail
root="$PWD"
out="$root/representation-results"
mkdir -p "$out"
worker=e1fc8ab27dad45d3fcd2b4269ce3db244454f034
git fetch --depth=1 origin "$worker"
git worktree add --detach "$RUNNER_TEMP/representation-worker" "$worker"
w="$RUNNER_TEMP/representation-worker"
export CODEGRAPH_BIN="$(bash "$w/.github/scripts/install-codegraph-release.sh" "$RUNNER_TEMP/representation-engine" approved-digest-only)"
p="$root/research/source-representation/represent.py"
rev=2812594e69d43098ef60f81f4efc404c071b0418
printf '%s\n' '{"file":"jmespath/parser.py","focus":["Parser.parse","Parser._do_parse","Parser._parse","Parser._expression"]}' > "$out/request.json"
common=(--worker "$w" --worker-revision "$worker" --repo jmespath/jmespath.py --revision "$rev" --request "$out/request.json" --archive "$out/graph.tar.gz")
python3 "$p" public-python "${common[@]}" --out "$out/fresh"
digest="$(sha256sum "$out/graph.tar.gz" | cut -d' ' -f1)"
python3 "$p" public-python "${common[@]}" --digest "$digest" --out "$out/restore"
python3 "$p" retained-gleam --out "$out/gleam"
python3 "$root/research/source-representation/qualify.py" "$out"
