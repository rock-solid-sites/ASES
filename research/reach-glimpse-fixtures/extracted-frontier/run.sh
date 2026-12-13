#!/usr/bin/env bash
set -euo pipefail
repo="$PWD";base="$repo/research/reach-glimpse-fixtures";script="$base/extracted-frontier"
export FRONTIER_ROOT=/tmp/frontier-cases RESULTS="$repo/results"
mkdir -p "$FRONTIER_ROOT" "$RESULTS" /tmp/frontier-lib /tmp/analyzer
python3 "$script/prepare.py" "$FRONTIER_ROOT" "$RESULTS"
for d in "$FRONTIER_ROOT"/*; do
  n=$(basename "$d")
  mkdir -p "$d/emitted"
  set +e
  gleam compile-package --target erlang --no-beam --package "$d" --out "$d/emitted" --lib /tmp/frontier-lib > "$RESULTS/$n-emit.log" 2>&1
  rc=$?
  set -e
  printf '%s %s\n' "$n" "$rc" >> "$RESULTS/compile-status.txt"
  if [ "$rc" -eq 0 ]; then touch "$d/compiled.ok"; fi
  for target in erlang javascript; do
    set +e
    (cd "$d" && gleam run --target "$target" -m verify) > "$RESULTS/$n-$target.log" 2>&1
    rc=$?
    set -e
    printf '%s %s %s\n' "$n" "$target" "$rc" >> "$RESULTS/runtime-status.txt"
  done
done
git init -q /tmp/glance
git -C /tmp/glance fetch --depth=1 https://github.com/lpil/glance.git a35f96711945b6541fc476ad13bed18428d0374e
git -C /tmp/glance checkout --detach FETCH_HEAD
(cd /tmp/glance && gleam build --target erlang)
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
cp mix.lock "$RESULTS/"
cp /tmp/glance/manifest.toml "$RESULTS/glance-manifest.toml"
mix run --no-start "$script/extract.exs" | tee "$RESULTS/extraction.log"
cd "$repo"
python3 "$script/compare.py" "$RESULTS"
