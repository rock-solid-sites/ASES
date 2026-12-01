#!/usr/bin/env bash
set -euo pipefail
root="${1:?absolute evidence directory required}"
[[ "$root" == /* && ! -e "$root" ]] || { echo 'New absolute evidence directory required' >&2; exit 1; }
mkdir -p "$root"
export B2_CACHE_ENABLED=false
export CODEGRAPH_PORTABLE_ARCHIVE="$root/peritus.tar.gz"
export CODEGRAPH_PORTABLE_MODE=export
export CODEGRAPH_RESULT_DIR="$root/fresh"
unset CODEGRAPH_PORTABLE_SHA256
/usr/bin/time -v -o "$root/fresh-time.txt" bash .github/scripts/qualify-codegraph-peritus.sh > "$root/fresh.log"
export CODEGRAPH_PORTABLE_MODE=restore
export CODEGRAPH_PORTABLE_SHA256="$(jq -er .sha256 "$root/fresh/portable-archive-receipt.json")"
export CODEGRAPH_RESULT_DIR="$root/restored"
/usr/bin/time -v -o "$root/restored-time.txt" bash .github/scripts/qualify-codegraph-peritus.sh > "$root/restored.log"
grep -Fq '**Index:** `fresh`' "$root/fresh.log"
grep -Fq '**Index:** `restored`' "$root/restored.log"
python3 - "$root" <<'PY'
import json, sys
from pathlib import Path
p=Path(sys.argv[1])
f,r=p/'fresh',p/'restored'
receipts=json.loads((f/'receipts.json').read_text())
assert len(receipts)==20 and all(x['status']=='ok' for x in receipts)
files=[x for x in f.iterdir() if x.name[:2].isdigit()]
assert files
for x in files:
    # The status operation reports runner-specific absolute paths.
    if x.name.endswith('-status.json'):
        continue
    assert x.read_bytes()==(r/x.name).read_bytes(), x.name
print("PASS: actual Peritus portable fresh and restored operation parity")
PY
export CODEGRAPH_RESULT_DIR="$root/rejected"
export CODEGRAPH_PORTABLE_SHA256="$(printf '%064d' 0)"
if bash .github/scripts/qualify-codegraph-peritus.sh > "$root/rejected.log" 2>&1; then
  echo 'Wrong digest accepted' >&2; exit 1
fi
grep -Fq 'checksum does not match object metadata or supplied digest' "$root/rejected.log"
! grep -Fq 'Building CodeGraph index' "$root/rejected.log"
echo 'PASS: mismatched portable digest rejected with no fresh fallback'
cat "$root/fresh-time.txt" "$root/restored-time.txt"
