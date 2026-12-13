#!/usr/bin/env bash
set -euo pipefail
repo="$PWD"; base="$repo/research/reach-glimpse-fixtures"; script="$base/module-scale"; out="$repo/results"
mkdir -p "$out" /tmp/option-analysis /tmp/option-generated /tmp/option-emit /tmp/option-lib
python3 "$script/prepare.py" /tmp/option-analysis "$out"
export FIXTURE_ROOT=/tmp/option-analysis/baseline/src RESULTS="$out" GENERATED=/tmp/option-generated
# Use exact upstream authority for approved CodeGraph release.
authority=c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba
mkdir -p /tmp/cg-authority/.github/scripts /tmp/cg-home /tmp/cg-tmp
git show "$authority:.github/codegraph-release.json" > /tmp/cg-authority/.github/codegraph-release.json
git show "$authority:.github/scripts/install-codegraph-release.sh" > /tmp/cg-authority/.github/scripts/install-codegraph-release.sh
cp /tmp/cg-authority/.github/codegraph-release.json "$out/release.json"
printf '%s\n' "$authority" > "$out/authority.txt"
/usr/bin/time -f '%e %M' -o "$out/emit-metric.txt" gleam compile-package --target erlang --no-beam --package /tmp/option-analysis/baseline --out /tmp/option-emit --lib /tmp/option-lib > "$out/emit.log" 2>&1
find /tmp/option-emit -name '*.erl' -type f -exec cp '{}' "$GENERATED/" \;
test -s "$GENERATED/gleam@option.erl"
sha256sum "$GENERATED"/*.erl > "$out/generated-sha256.txt"
engine="$(bash /tmp/cg-authority/.github/scripts/install-codegraph-release.sh /tmp/cg-bundle approved-digest-only 2> "$out/install.log")"
cg(){ env -i PATH="$PATH" HOME=/tmp/cg-home TMPDIR=/tmp/cg-tmp LANG=C.UTF-8 NO_COLOR=1 CODEGRAPH_NO_DAEMON=1 CODEGRAPH_NO_WATCH=1 CODEGRAPH_TELEMETRY=0 "$engine" "$@"; }
# Record cold index time and native database. No production cache mutation.
t0=$(date +%s%N); (cd "$GENERATED" && cg init --yes "$GENERATED") > "$out/cg-index.log" 2>&1; t1=$(date +%s%N); printf '%s\n' "$((t1-t0))" > "$out/cg-index-ns.txt"
(cd "$GENERATED" && cg status --json "$GENERATED") > "$out/cg-status.json"
cp "$GENERATED/.codegraph/codegraph.db" "$out/generated.db"
mkdir -p "$out/generated"; cp "$GENERATED"/*.erl "$out/generated/"
# Build native Reach + Glance exactly as the earlier qualified isolated fixture.
git init -q /tmp/glance
git -C /tmp/glance fetch --depth=1 https://github.com/lpil/glance.git a35f96711945b6541fc476ad13bed18428d0374e
git -C /tmp/glance checkout --detach FETCH_HEAD
(cd /tmp/glance && gleam build --target erlang)
mkdir -p /tmp/analyzer
cd /tmp/analyzer
cat > mix.exs <<'EOF'
defmodule FixtureResearch.MixProject do
  use Mix.Project
  def project do
    [app: :fixture_research, version: "0.0.1", deps: [
      {:reach, git: "https://github.com/elixir-vibe/reach.git", ref: "b4123f70bbb51de7d77019b8964f62e50e36e6ec"},
      {:jason, "~> 1.4"}
    ]]
  end
end
EOF
mix local.hex --force
mix local.rebar --force
mix deps.get
git -C deps/reach apply "$base/phase4/reach.patch"
mix deps.compile
cp mix.lock "$out/"
cp /tmp/glance/manifest.toml "$out/glance-manifest.toml"
/usr/bin/time -f '%e %M' -o "$out/oracle-metric.txt" mix run --no-start "$script/oracle.exs" > "$out/oracle.log" 2>&1
/usr/bin/time -f '%e %M' -o "$out/reach-metric.txt" mix run --no-start "$script/native.exs" > "$out/reach.log" 2>&1
cd "$repo"
python3 "$script/compare.py" "$out"
