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
# Verify the credential-free installer route on a separate exact bundle.
# Signer attestation was already verified in the qualification job's default install.
second_engine="$(mktemp -d "${RUNNER_TEMP:-/tmp}/codegraph-portable-engine.XXXXXXXX")"
trap 'rm -rf -- "$second_engine"' EXIT
CODEGRAPH_BIN="$(env -u GH_TOKEN -u GITHUB_TOKEN bash .github/scripts/install-codegraph-release.sh "$second_engine" approved-digest-only)"
export CODEGRAPH_BIN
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
# Negative control: intact archive hash but incompatible producer identity.
python3 - "$CODEGRAPH_PORTABLE_ARCHIVE" "$root/wrong-producer.tar.gz" <<'PY'
import io,json,tarfile,sys
with tarfile.open(sys.argv[1],"r:gz") as source, tarfile.open(sys.argv[2],"w:gz") as dest:
    for member in source:
        if member.name==".codegraph-b2-manifest.json":
            data=json.load(source.extractfile(member))
            data["producer"]["release_bundle_sha256"]="0"*64
            raw=json.dumps(data).encode()
            member.size=len(raw)
            dest.addfile(member,io.BytesIO(raw))
        else:
            dest.addfile(member, source.extractfile(member) if member.isfile() else None)
PY
good_archive="$CODEGRAPH_PORTABLE_ARCHIVE"
export CODEGRAPH_PORTABLE_ARCHIVE="$root/wrong-producer.tar.gz"
export CODEGRAPH_PORTABLE_SHA256="$(sha256sum "$CODEGRAPH_PORTABLE_ARCHIVE" | cut -d ' ' -f 1)"
export CODEGRAPH_RESULT_DIR="$root/rejected-producer"
if bash .github/scripts/qualify-codegraph-peritus.sh > "$root/rejected-producer.log" 2>&1; then
  echo 'Wrong producer identity accepted' >&2; exit 1
fi
grep -Fq 'Portable archive producer release identity mismatch' "$root/rejected-producer.log"
! grep -Fq 'Building CodeGraph index' "$root/rejected-producer.log"
rm -f "$CODEGRAPH_PORTABLE_ARCHIVE"
export CODEGRAPH_PORTABLE_ARCHIVE="$good_archive"
export CODEGRAPH_PORTABLE_MODE=export
unset CODEGRAPH_PORTABLE_SHA256
before="$(sha256sum "$good_archive")"
if bash .github/scripts/qualify-codegraph-peritus.sh > "$root/rejected-overwrite.log" 2>&1; then
  echo 'Existing export accepted' >&2; exit 1
fi
grep -Fq 'Portable export destination unavailable or already exists' "$root/rejected-overwrite.log"
[[ "$before" == "$(sha256sum "$good_archive")" ]]
echo 'PASS: wrong producer rejected and existing archive protected from overwrite'
cat "$root/fresh-time.txt" "$root/restored-time.txt"
