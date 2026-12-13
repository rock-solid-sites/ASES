#!/usr/bin/env bash
set -euo pipefail

# Public issue titles and manual dispatch share the same validated source selector.
if [[ "${1:-}" == "--issue-title" ]]; then
  [[ $# -eq 3 && "$2" == '[codegraph] '* ]] || { echo 'Invalid CodeGraph issue title' >&2; exit 1; }
  request="${2#\[codegraph\] }"
  question="$3"
  repo="${request%%@*}"
  revision=""
  if [[ "$request" == *@* ]]; then
    revision="${request#*@}"
    [[ -n "$revision" ]] || { echo 'Empty revision suffix' >&2; exit 1; }
  fi
else
  [[ $# -ge 2 && $# -le 3 ]] || { echo 'Usage: owner/repository or approved HTTPS forge URL, question [revision]' >&2; exit 1; }
  repo="$1"
  question="$2"
  revision="${3:-}"
fi
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
release_manifest="$script_dir/../codegraph-release.json"
cli_version="$(jq -er .version "$release_manifest")"
expected_extraction="$(jq -er .extraction "$release_manifest")"
cache_enabled="${B2_CACHE_ENABLED:-false}"
portable_mode="${CODEGRAPH_PORTABLE_MODE:-}"
portable_path="${CODEGRAPH_PORTABLE_ARCHIVE:-}"
portable_sha="${CODEGRAPH_PORTABLE_SHA256:-}"
# Trusted executor environment only, never accepted from an issue/request body.
case "$portable_mode" in
  '') [[ -z "$portable_path$portable_sha" ]] || { echo 'Portable archive mode required' >&2; exit 1; } ;;
  export|restore)
    [[ "$cache_enabled" == false && "$portable_path" == /* ]] || { echo 'Portable archive mode requires B2 disabled and absolute archive path' >&2; exit 1; }
    git -C "$script_dir" show HEAD:.github/codegraph-release.json | cmp - "$release_manifest" || { echo 'Portable archive release manifest differs from checked-out authority' >&2; exit 1; }
    if [[ "$portable_mode" == export ]]; then
      [[ -z "$portable_sha" && ! -e "$portable_path" && ! -L "$portable_path" && -d "$(dirname "$portable_path")" ]] || { echo 'Portable export destination unavailable or already exists' >&2; exit 1; }
    else
      [[ "$portable_sha" =~ ^[a-f0-9]{64}$ && -f "$portable_path" && ! -L "$portable_path" ]] || { echo 'Portable restore requires an existing regular archive and exact SHA-256' >&2; exit 1; }
    fi ;;
  *) echo 'Invalid portable archive mode' >&2; exit 1 ;;
esac

# Preserve legacy GitHub identities; non-GitHub sources are forge-qualified.
source_selector="$(python3 "$script_dir/codegraph-source.py" normalize "$repo")"
IFS=$'\t' read -r repo canonical_url cache_repo <<<"$source_selector"
if [[ -z "${question//[[:space:]]/}" || ${#question} -gt 24000 ]]; then
  echo 'Invalid request body' >&2
  exit 1
fi

# Only full object IDs or explicit branch/tag refs, never revision expressions or refspecs.
if [[ -n "$revision" ]]; then
  if [[ "$revision" =~ ^([0-9a-fA-F]{40}|[0-9a-fA-F]{64})$ ]]; then
    revision_kind=sha
  elif [[ ${#revision} -le 255 && "$revision" =~ ^refs/(heads|tags)/[A-Za-z0-9._/-]+$ ]] && git check-ref-format "$revision"; then
    revision_kind=ref
  else
    echo 'Invalid revision: use refs/heads/..., refs/tags/... or a full 40- or 64-hex commit ID' >&2
    exit 1
  fi
fi
export GIT_TERMINAL_PROMPT=0

if [[ "$cache_enabled" == 'true' ]]; then
  for name in B2_BUCKET B2_REGION B2_ENDPOINT AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY; do
    if [[ -z "${!name:-}" ]]; then
      echo "Required GitHub environment setting is missing: $name" >&2
      exit 1
    fi
  done
fi

export CODEGRAPH_NO_DAEMON=1
export CODEGRAPH_NO_WATCH=1
export CODEGRAPH_TELEMETRY=0

temp_root="${RUNNER_TEMP:-${TMPDIR:-/tmp}}/codegraph-public-explore-${RANDOM}-${RANDOM}"
source_dir="$temp_root/source"
archive="$temp_root/index.tar.gz"
manifest="$temp_root/manifest.json"
engine="${CODEGRAPH_BIN:-}"
mkdir -p "$source_dir" "$temp_root/home" "$temp_root/tmp"
trap 'rm -rf "$temp_root"' EXIT
result_dir="${CODEGRAPH_RESULT_DIR:-$temp_root/results}"
mkdir -p "$result_dir"
printf '%s' "$question" | python3 "$script_dir/codegraph-request.py" parse "$temp_root/plan.json"
if [[ -z "$engine" ]]; then
  engine="$(bash "$script_dir/install-codegraph-release.sh" "$temp_root/codegraph")"
fi
cg() {
  env -i PATH="$PATH" HOME="$temp_root/home" TMPDIR="$temp_root/tmp" LANG=C.UTF-8 NO_COLOR=1 CODEGRAPH_NO_DAEMON=1 CODEGRAPH_NO_WATCH=1 CODEGRAPH_TELEMETRY=0 "$engine" "$@"
}

# No checkout credentials or credential helper: targets must be public.
# New forge transport is explicitly resolved and may not follow Git redirects.
if [[ "$canonical_url" == https://github.com/* ]]; then
  url="$canonical_url"
  public_git() {
    git -c credential.helper= -c http.https://github.com/.extraheader= "$@"
  }
else
  url="$(env -i PATH="$PATH" HOME="$temp_root/home" LANG=C.UTF-8 python3 "$script_dir/codegraph-source.py" resolve "$repo")"
  public_git() {
    env -i PATH="$PATH" HOME="$temp_root/home" TMPDIR="$temp_root/tmp" LANG=C.UTF-8 \
      GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0 \
      git -c credential.helper= -c http.extraHeader= -c http.followRedirects=false \
      -c protocol.allow=never -c protocol.https.allow=always -c core.hooksPath=/dev/null "$@"
  }
fi
if [[ -z "$revision" ]]; then
  public_git clone --quiet --depth 1 --no-tags "$url" "$source_dir"
  commit="$(public_git -C "$source_dir" rev-parse --verify HEAD^{commit})"
else
  fetch_revision="$revision"
  if [[ "$revision_kind" == sha ]]; then
    expected_object="${revision,,}"
    fetch_revision="$expected_object"
  else
    # Record the exact advertised object before fetch; reject a ref that moves.
    advertised="$(public_git ls-remote --exit-code "$url" "$revision" "$revision^{}")" || {
      echo 'Requested revision unavailable' >&2
      exit 1
    }
    expected_object="$(awk -v ref="$revision" '$2 == ref {print $1}' <<<"$advertised")"
    [[ "$expected_object" =~ ^([0-9a-f]{40}|[0-9a-f]{64})$ ]] || { echo 'Requested ref is missing or ambiguous' >&2; exit 1; }
  fi
  object_format=sha1
  [[ ${#expected_object} -ne 64 ]] || object_format=sha256
  public_git -C "$source_dir" init --quiet --object-format="$object_format"
  public_git -C "$source_dir" remote add origin "$url"
  public_git -C "$source_dir" fetch --quiet --depth 1 --no-tags origin "$fetch_revision" || {
    echo 'Requested revision unavailable; no fallback to HEAD' >&2
    exit 1
  }
  actual_object="$(public_git -C "$source_dir" rev-parse --verify FETCH_HEAD)"
  [[ "$actual_object" == "$expected_object" ]] || { echo 'Requested ref moved during resolution; refusing a different snapshot' >&2; exit 1; }
  commit="$(public_git -C "$source_dir" rev-parse --verify 'FETCH_HEAD^{commit}')" || {
    echo 'Requested revision is not a commit' >&2
    exit 1
  }
  if [[ "$revision_kind" == sha && "$commit" != "$expected_object" ]]; then
    echo 'Requested SHA does not identify a commit' >&2
    exit 1
  fi
  public_git -C "$source_dir" checkout --quiet --detach "$commit"
fi
if [[ ! "$commit" =~ ^([0-9a-f]{40}|[0-9a-f]{64})$ || "$(public_git -C "$source_dir" rev-parse --verify HEAD)" != "$commit" ]]; then
  echo 'Checkout returned an invalid or mismatched commit ID' >&2
  exit 1
fi

if [[ ! -x "$engine" || "$(cg --version)" != "$cli_version" ]]; then
  echo "Unexpected CodeGraph CLI version; expected $cli_version" >&2
  exit 1
fi

cache_key="codegraph/v1/${cache_repo}/${commit}/codegraph-${cli_version}-linux-x64"
archive_key="${cache_key}.tar.gz"
cache_hit=false
cache_object_exists=false

if [[ "$cache_enabled" == 'true' ]]; then
  aws_args=(--endpoint-url "$B2_ENDPOINT" --region "$B2_REGION")
  check_object() {
    local key="$1" error_file="$2"
    if aws s3api head-object --bucket "$B2_BUCKET" --key "$key" "${aws_args[@]}" >/dev/null 2>"$error_file"; then
      return 0
    fi
    if grep -Eqi '404|Not Found|NoSuchKey' "$error_file"; then
      return 1
    fi
    cat "$error_file" >&2
    echo "Unable to check Backblaze object: $key" >&2
    return 2
  }

  status=0
  check_object "$archive_key" "$temp_root/archive-head.err" && cache_object_exists=true || status=$?
  if [[ "$status" -gt 1 ]]; then exit 1; fi
  if [[ "$status" -eq 0 ]]; then
    cache_object_exists=true
  else
    cache_object_exists=false
  fi

  if [[ "$cache_object_exists" == true ]]; then
    head_json="$(aws s3api head-object --bucket "$B2_BUCKET" --key "$archive_key" "${aws_args[@]}")"
    expected_archive_hash="$(jq -er '.Metadata.sha256 | select(test("^[0-9a-f]{64}$"))' <<<"$head_json")" || {
      echo 'Backblaze cache object is missing valid SHA-256 metadata' >&2
      exit 1
    }
    aws s3api get-object --bucket "$B2_BUCKET" --key "$archive_key" "${aws_args[@]}" "$archive" >/dev/null
  fi
elif [[ "$portable_mode" == restore ]]; then
  cp -- "$portable_path" "$archive"
  expected_archive_hash="$portable_sha"
  cache_object_exists=true
fi

if [[ "$cache_object_exists" == true ]]; then
    archive_hash="$(sha256sum "$archive" | cut -d ' ' -f 1)"
    if [[ "$archive_hash" != "$expected_archive_hash" ]]; then
      echo 'Snapshot checksum does not match object metadata or supplied digest' >&2
      exit 1
    fi
    tar -tzf "$archive" > "$temp_root/archive-files.txt"
    python3 - "$temp_root/archive-files.txt" <<'PY'
from pathlib import PurePosixPath
import sys
for line in open(sys.argv[1], encoding="utf-8"):
    path = PurePosixPath(line.rstrip("\n"))
    if path.is_absolute() or ".." in path.parts or path.parts[0] not in {".codegraph", ".codegraph-b2-manifest.json"}:
        raise SystemExit("Backblaze archive contains an unsafe path")
PY
    python3 - "$archive" <<'PY'
import sys, tarfile
with tarfile.open(sys.argv[1], "r:gz") as archive:
    for member in archive.getmembers():
        if not (member.isfile() or member.isdir()):
            raise SystemExit("Backblaze archive contains a link or special file")
        if member.name.startswith(".codegraph-b2-manifest.json/"):
            raise SystemExit("Backblaze archive manifest must be a regular file")
PY
    tar -xzf "$archive" --no-same-owner --no-same-permissions -C "$source_dir"
    mv "$source_dir/.codegraph-b2-manifest.json" "$manifest"
    jq -e --arg repo "$repo" --arg commit "$commit" --arg version "$cli_version" \
      '.manifest_version == 1 and .repository == $repo and .commit == $commit and .codegraph_version == $version and .platform == "linux-x64" and (.extraction_version | type == "number") and (.database_sha256 | test("^[0-9a-f]{64}$"))' \
      "$manifest" >/dev/null || {
        echo 'Backblaze cache manifest is invalid or does not match this source and CodeGraph version' >&2
        exit 1
      }

    if [[ "$portable_mode" == restore ]]; then
      [[ -f "$source_dir/.codegraph/codegraph.db" && ! -s "$source_dir/.codegraph/codegraph.db-wal" ]] || { echo 'Portable archive database missing or WAL nonempty' >&2; exit 1; }
      [[ "$(sha256sum "$source_dir/.codegraph/codegraph.db" | cut -d ' ' -f 1)" == "$(jq -r .database_sha256 "$manifest")" ]] || { echo 'Portable archive database checksum mismatch before engine access' >&2; exit 1; }
      jq -e --arg digest "$(jq -r .sha256 "$release_manifest")" \
        --arg manifest_sha "$(sha256sum "$release_manifest" | cut -d ' ' -f 1)" \
        --arg version "$cli_version" --argjson extraction "$expected_extraction" \
        '.producer.release_bundle_sha256 == $digest and .producer.release_manifest_sha256 == $manifest_sha and .producer.release_version == $version and .producer.cli_version == $version and .producer.extraction_version == $extraction and .producer.platform == "linux-x64" and (.producer.release_authority_commit | test("^[a-f0-9]{40}$"))' "$manifest" >/dev/null || { echo 'Portable archive producer release identity mismatch' >&2; exit 1; }
    fi
    status_json="$(cg status --json "$source_dir")"
    jq -e --arg version "$cli_version" --arg extraction "$expected_extraction" \
      '.initialized == true and .index.state == "complete" and .index.reindexRecommended == false and .index.builtWithVersion == $version and (.index.builtWithExtractionVersion | tostring) == $extraction' \
      <<<"$status_json" >/dev/null || {
        echo 'Restored CodeGraph index is incomplete or incompatible; refusing to query it' >&2
        exit 1
      }
    database_hash="$(sha256sum "$source_dir/.codegraph/codegraph.db" | cut -d ' ' -f 1)"
    if [[ "$(jq -r '.extraction_version' "$manifest")" != "$expected_extraction" || "$database_hash" != "$(jq -r '.database_sha256' "$manifest")" ]]; then
      echo 'Restored CodeGraph database checksum does not match its manifest' >&2
      exit 1
    fi
    cache_hit=true
    echo "Restored verified CodeGraph index for $repo at $commit"
fi

if [[ "$cache_hit" != true ]]; then
  echo "Building CodeGraph index for $repo at $commit"
  cg init --yes "$source_dir" > "$temp_root/codegraph-index.log" 2>&1 || {
    tail -n 60 "$temp_root/codegraph-index.log" >&2
    exit 1
  }
  status_json="$(cg status --json "$source_dir")"
  jq -e --arg version "$cli_version" --arg extraction "$expected_extraction" \
    '.initialized == true and .index.state == "complete" and .index.reindexRecommended == false and .index.builtWithVersion == $version and (.index.builtWithExtractionVersion | tostring) == $extraction' \
    <<<"$status_json" >/dev/null || {
      echo 'Fresh CodeGraph index is incomplete or incompatible' >&2
      exit 1
    }
fi

python3 - "$source_dir/.codegraph/codegraph.db" <<'PY'
import sqlite3, sys
with sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True) as db:
    result = db.execute("PRAGMA quick_check").fetchone()[0]
    if result != "ok":
        raise SystemExit(f"SQLite quick_check failed: {result}")
PY

printf '**Repository:** `%s`  \n**Requested revision:** `%s`  \n**Commit:** `%s`  \n**CodeGraph:** `%s`  \n**Index:** `%s`\n\n' \
  "$repo" "${revision:-default HEAD}" "$commit" "$cli_version" "$([[ "$cache_hit" == true ]] && echo restored || echo fresh)" > "$temp_root/codegraph-answer.md"
printf '%s\n' "$status_json" > "$result_dir/index-status.json"
cp "$release_manifest" "$result_dir/release.json"
cp "$temp_root/codegraph-answer.md" "$result_dir/provenance.md"
query_rc=0
python3 "$script_dir/codegraph-request.py" run "$temp_root/plan.json" "$engine" "$source_dir" "$result_dir" "$temp_root/home" || query_rc=$?
if [[ -f "$result_dir/preview.md" ]]; then
  cat "$result_dir/preview.md" >> "$temp_root/codegraph-answer.md"
fi
if [[ "$query_rc" -ne 0 ]]; then
  cat "$temp_root/codegraph-answer.md"
  echo 'One or more research operations failed; inspect receipts and diagnostics.' >&2
  exit "$query_rc"
fi

if [[ ( "$cache_enabled" == 'true' || "$portable_mode" == export ) && "$cache_hit" != true ]]; then
  if [[ "$portable_mode" == export ]]; then
    python3 - "$source_dir/.codegraph/codegraph.db" <<'PY'
import sqlite3, sys
from pathlib import Path
p = Path(sys.argv[1])
with sqlite3.connect(p) as db:
    checkpoint = db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
    if checkpoint[0] != 0 or db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
        raise SystemExit("Portable archive database not closed/healthy")
wal = Path(str(p) + "-wal")
if wal.exists() and wal.stat().st_size:
    raise SystemExit("Portable archive WAL not empty")
PY
  fi
  database_hash="$(sha256sum "$source_dir/.codegraph/codegraph.db" | cut -d ' ' -f 1)"
  extraction_version="$(jq -r '.index.builtWithExtractionVersion' <<<"$status_json")"
  cat > "$manifest" <<EOF
{
  "manifest_version": 1,
  "repository": "$repo",
  "commit": "$commit",
  "codegraph_version": "$cli_version",
  "extraction_version": $extraction_version,
  "platform": "linux-x64",
  "database_sha256": "$database_hash",
  "file_count": $(jq -r '.fileCount' <<<"$status_json"),
  "node_count": $(jq -r '.nodeCount' <<<"$status_json"),
  "edge_count": $(jq -r '.edgeCount' <<<"$status_json")
}
EOF
  if [[ "$portable_mode" == export ]]; then
    authority="$(git -C "$script_dir" rev-parse --verify HEAD)"
    jq --arg authority "$authority" \
      --arg manifest_sha "$(sha256sum "$release_manifest" | cut -d ' ' -f 1)" \
      --arg digest "$(jq -r .sha256 "$release_manifest")" \
      --arg version "$cli_version" --argjson extraction "$expected_extraction" \
      '.producer={release_authority_commit:$authority,release_manifest_sha256:$manifest_sha,release_bundle_sha256:$digest,release_version:$version,extraction_version:$extraction,platform:"linux-x64",cli_version:$version}' \
      "$manifest" > "$temp_root/producer.json"
    mv "$temp_root/producer.json" "$manifest"
  fi
  cp "$manifest" "$source_dir/.codegraph-b2-manifest.json"
  tar -czf "$archive" -C "$source_dir" .codegraph .codegraph-b2-manifest.json
  archive_hash="$(sha256sum "$archive" | cut -d ' ' -f 1)"
  if [[ "$portable_mode" == export ]]; then
    export_tmp="$(mktemp "$(dirname "$portable_path")/.codegraph-export.XXXXXXXX")"
    cp -- "$archive" "$export_tmp"
    if ! ln -T -- "$export_tmp" "$portable_path"; then
      rm -f -- "$export_tmp"
      echo 'Portable archive publication collision' >&2; exit 1
    fi
    rm -f -- "$export_tmp"
    jq -n --arg sha256 "$archive_hash" --arg repository "$repo" --arg commit "$commit" \
      --argjson bytes "$(wc -c < "$archive")" \
      '{sha256:$sha256,repository:$repository,commit:$commit,bytes:$bytes}' > "$result_dir/portable-archive-receipt.json"
    echo "Exported verified CodeGraph index ($archive_hash; $(wc -c < "$archive" | tr -d ' ') compressed bytes)"
  else
    aws s3api put-object --bucket "$B2_BUCKET" --key "$archive_key" --body "$archive" \
      --metadata "sha256=$archive_hash" "${aws_args[@]}" >/dev/null
    echo "Stored verified CodeGraph index ($archive_hash; $(wc -c < "$archive" | tr -d ' ') compressed bytes)"
  fi
fi

echo '--- Resource evidence ---'
printf 'RESOURCE_BYTES source=%s index=%s\n' "$(du -sb "$source_dir" | cut -f1)" "$(du -sb "$source_dir/.codegraph" | cut -f1)"
du -sh "$source_dir/.codegraph"
wc -c "$temp_root/codegraph-answer.md"
cat "$temp_root/codegraph-answer.md"
