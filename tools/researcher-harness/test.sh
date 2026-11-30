#!/usr/bin/env bash
set -euo pipefail
base=$(cd -- "$(dirname -- "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/bin"
cat > "$tmp/bin/lean" <<'MOCK'
#!/bin/bash
if [[ $1 == --version ]]; then
  printf 'Lean (version %s, mock)\n' "${MOCK_VERSION:-4.19.0}"
  exit 0
fi
case $(cat "$1") in
  slow) sleep 5;;
  fail) echo 'mock error' >&2; exit 3;;
  *) echo 'mock output';;
esac
MOCK
chmod +x "$tmp/bin/lean"
export PATH="$tmp/bin:$PATH"
pass=0
check() { "$@" || { echo "FAIL: $*" >&2; exit 1; }; pass=$((pass+1)); }
run() { bash "$base/harness.sh" "$@"; }
reject() { local expected=$1; shift; local rc=0; run "$@" > /dev/null || rc=$?; [[ $rc == "$expected" ]]; }
field() { grep -Fxq -- "$2" "$1/receipt.tsv"; }
printf 'ok\n' > "$tmp/a.lean"
printf 'fail\n' > "$tmp/b.lean"
printf 'slow\n' > "$tmp/c.lean"
check bash -n "$base/harness.sh"
run inventory > "$tmp/inventory"
check grep -q $'^lean\tpresent\tLean (version 4.19.0' "$tmp/inventory"
run run lean "$tmp/a.lean" "$tmp/ok" > /dev/null
check field "$tmp/ok" $'status\tprocess-ok'
check field "$tmp/ok" $'semantic_outcome\tnot-qualified'
check field "$tmp/ok" "$(printf 'input_sha256\t%s' "$(sha256sum "$tmp/a.lean" | cut -d ' ' -f1)")"
check reject 1 run lean "$tmp/a.lean" "$tmp/ok"
check reject 3 run lean "$tmp/b.lean" "$tmp/fail"
check field "$tmp/fail" $'status\tprocess-failed'
export MOCK_VERSION=4.35.0
check reject 69 run lean "$tmp/a.lean" "$tmp/version"
check field "$tmp/version" $'status\tblocked'
unset MOCK_VERSION
check reject 124 run lean "$tmp/c.lean" "$tmp/timeout" 1
check field "$tmp/timeout" $'status\ttimeout-or-killed'
check reject 64 run other "$tmp/a.lean" "$tmp/invalid"
check reject 64 run lean "$tmp/a.lean" "$tmp/invalid" 0
check reject 66 run lean "$tmp/missing" "$tmp/invalid"
# Confirm both solver adapters pass the intended arguments to trusted mock CLIs.
cat > "$tmp/bin/z3" <<'MOCK'
#!/bin/bash
if [[ $1 == --version ]]; then echo 'Z3 mock'; exit 0; fi
[[ $# == 2 && $1 == -smt2 && $2 == ./input.smt2 ]] || exit 42
echo unsat
MOCK
cat > "$tmp/bin/cvc5" <<'MOCK'
#!/bin/bash
if [[ $1 == --version ]]; then echo 'cvc5 mock'; exit 0; fi
[[ $# == 3 && $1 == --incremental && $2 == --lang=smt2 && $3 == ./input.smt2 ]] || exit 42
echo unknown
MOCK
chmod +x "$tmp/bin/z3" "$tmp/bin/cvc5"
printf '(check-sat)\n' > "$tmp/input.smt2"
run run z3 "$tmp/input.smt2" "$tmp/z3" > /dev/null
check grep -Fxq unsat "$tmp/z3/stdout.log"
check field "$tmp/z3" $'semantic_outcome\tnot-qualified'
run run cvc5 "$tmp/input.smt2" "$tmp/cvc5" > /dev/null
check grep -Fxq unknown "$tmp/cvc5/stdout.log"
check field "$tmp/cvc5" $'semantic_outcome\tnot-qualified'
printf '%s mock-wrapper assertions passed; no real theorem proved\n' "$pass"
