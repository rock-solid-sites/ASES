#!/usr/bin/env bash
# Opt-in AppVeyor public-source pilot. No provider/storage credentials in the worker.
set -euo pipefail
expected="${1:?exact ASES worker commit required}"
[[ "$expected" =~ ^[a-f0-9]{40}$ ]] || exit 64
[[ "${APPVEYOR_REPO_COMMIT:-}" == "$expected" && "$(git rev-parse HEAD)" == "$expected" ]] || { echo 'ASES worker revision mismatch' >&2; exit 65; }
[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || { echo 'Unsupported runner platform' >&2; exit 65; }
for cmd in git curl jq python3 tar sha256sum timeout; do command -v "$cmd" >/dev/null || { echo "Missing $cmd" >&2; exit 69; }; done
test -x /usr/bin/time
python3 -c 'import sys; assert sys.version_info >= (3,10), sys.version'
root="$(mktemp -d)"
trap 'rm -rf -- "$root"' EXIT
dest="$PWD/codegraph-ci-result.tar.gz"
[[ ! -e "$dest" && ! -L "$dest" ]] || { echo 'Artifact path already exists' >&2; exit 65; }
mkdir "$root/evidence"
{
  printf 'worker_commit=%s\n' "$expected"
  printf 'provider=appveyor\n'
  printf 'build_id=%s job_id=%s\n' "${APPVEYOR_BUILD_ID:-unknown}" "${APPVEYOR_JOB_ID:-unknown}"
  uname -srmo
  nproc
  free -b
  df -k "$root"
  python3 --version
} | tee "$root/evidence/runner.txt"
# Exact approved bytes, not a claim that AppVeyor reverified signer attestation.
CODEGRAPH_BIN="$(timeout 180s env -u GH_TOKEN -u GITHUB_TOKEN bash .github/scripts/install-codegraph-release.sh "$root/engine" approved-digest-only)"
[[ -x "$CODEGRAPH_BIN" ]] || { echo "Approved engine unavailable" >&2; exit 69; }
export CODEGRAPH_BIN
du -sb "$root/engine/bundle" > "$root/evidence/engine-size.txt"
export B2_CACHE_ENABLED=false
export CODEGRAPH_PORTABLE_MODE=export
export CODEGRAPH_PORTABLE_ARCHIVE="$root/evidence/peritus.tar.gz"
unset CODEGRAPH_PORTABLE_SHA256
export CODEGRAPH_RESULT_DIR="$root/evidence/results"
set +e
/usr/bin/time -v -o "$root/evidence/resource-time.txt" timeout --signal=TERM --kill-after=15s 900s bash .github/scripts/qualify-codegraph-peritus.sh > "$root/evidence/qualification.log" 2>&1
rc=$?
set -e
cat "$root/evidence/resource-time.txt"
tail -50 "$root/evidence/qualification.log"
[[ "$rc" == 0 ]] || exit "$rc"
grep -Fq 'PASS: Peritus five definitions' "$root/evidence/qualification.log"
grep -Fq 'Exported verified CodeGraph index' "$root/evidence/qualification.log"
jq -e '.repository=="Corvidae-Coding-Projects/Project-Peritus" and .commit=="9af00845b71a4ee793ecc2f9b5d05adb749a009d"' "$root/evidence/results/portable-archive-receipt.json" >/dev/null
actual="$(sha256sum "$root/evidence/peritus.tar.gz" | cut -d ' ' -f 1)"
[[ "$actual" == "$(jq -r .sha256 "$root/evidence/results/portable-archive-receipt.json")" ]]
tar -czf "$dest" -C "$root/evidence" .
echo "APPVEYOR_CODEGRAPH_ARTIFACT_SHA256=$(sha256sum "$dest" | cut -d ' ' -f 1)"
echo "APPVEYOR_CODEGRAPH_ARCHIVE_SHA256=$actual"
echo 'APPVEYOR_CODEGRAPH_QUALIFICATION=pass'
