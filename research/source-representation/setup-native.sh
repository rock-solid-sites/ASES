#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
research="$root/research/reach-glimpse-fixtures"
dest="$1"
test ! -e "$dest"
mkdir -p "$dest/analyzer" "$dest/glance"
dest="$(realpath "$dest")"
printf '%s  %s\n' 9250fdf42d81c8147a44255b63f725ecb5841c09aeb8b8100c27bf3ed6163d90 "$research/semantic-contract/evidence/reach-inventory-qualified.zip" | sha256sum -c -
unzip -p "$research/semantic-contract/evidence/reach-inventory-qualified.zip" mix.lock > "$dest/analyzer/mix.lock"
cp "$dest/analyzer/mix.lock" "$dest/expected-mix.lock"
git -C "$dest/glance" init -q
git -C "$dest/glance" fetch --depth=1 https://github.com/lpil/glance.git a35f96711945b6541fc476ad13bed18428d0374e
git -C "$dest/glance" checkout --detach FETCH_HEAD
(cd "$dest/glance" && gleam build --target erlang)
cd "$dest/analyzer"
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
cmp mix.lock "$dest/expected-mix.lock"
git -C deps/reach apply "$research/phase4/reach.patch"
mix deps.compile
