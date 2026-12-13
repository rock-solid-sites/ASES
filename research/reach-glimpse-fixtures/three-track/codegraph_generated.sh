#!/usr/bin/env bash
set -euo pipefail
repo="$PWD"
research="$repo/research/reach-glimpse-fixtures"
results="$repo/results/generated"
mkdir -p "$results" /tmp/cg-source /tmp/cg-generated /tmp/cg-home /tmp/cg-tmp /tmp/cg-emit /tmp/cg-lib
archive="$research/phase4/qualified.zip"
printf '%s  %s\n' 0916e005f42cbb494526c4f7046ae2c62495e16c978ff0b5df2202f447ed84f2 "$archive" | sha256sum -c -
unzip -q "$archive" 'source/*' -d /tmp/cg-source
source=/tmp/cg-source/source
authority=c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba
git show "$authority:.github/codegraph-release.json" > "$results/release.json"
mkdir -p /tmp/cg-authority/.github/scripts
cp "$results/release.json" /tmp/cg-authority/.github/codegraph-release.json
git show "$authority:.github/scripts/install-codegraph-release.sh" > /tmp/cg-authority/.github/scripts/install-codegraph-release.sh
engine="$(bash /tmp/cg-authority/.github/scripts/install-codegraph-release.sh /tmp/cg-bundle approved-digest-only 2> "$results/install.log")"
printf '%s\n' "$authority" > "$results/authority-revision.txt"
sha256sum "$results/release.json" > "$results/manifest-sha256.txt"
cg() { env -i PATH="$PATH" HOME=/tmp/cg-home TMPDIR=/tmp/cg-tmp LANG=C.UTF-8 NO_COLOR=1 CODEGRAPH_NO_DAEMON=1 CODEGRAPH_NO_WATCH=1 CODEGRAPH_TELEMETRY=0 "$engine" "$@"; }
cg --version > "$results/codegraph-version.txt"
gleam --version > "$results/gleam-version.txt"
gleam compile-package --help > "$results/compile-help.txt"
gleam compile-package --target erlang --no-beam --package "$source" --out /tmp/cg-emit --lib /tmp/cg-lib > "$results/gleam-emit.log" 2>&1
find /tmp/cg-emit -type f | sort > "$results/generated-paths.txt"
python3 - "$source" /tmp/cg-emit /tmp/cg-generated "$results" <<'PY'
import pathlib,shutil,sys,hashlib,json
s,e,g,o=map(pathlib.Path,sys.argv[1:])
inventory={}
for p in sorted(e.rglob("*.erl")):
    q=g/p.name
    assert not q.exists(),p
    shutil.copyfile(p,q)
    inventory[p.name]={"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"emitted_path":str(p.relative_to(e))}
assert "fixture.erl" in inventory and "scope_cases.erl" in inventory
# Bind every origin byte to the compiler-derived representation separately.
origin={str(p.relative_to(s)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((s/"src").rglob("*")) if p.is_file()}
(o/"generated-inventory.json").write_text(json.dumps({"origin":origin,"generated":inventory,"origin_archive_sha256":"0916e005f42cbb494526c4f7046ae2c62495e16c978ff0b5df2202f447ed84f2","compiler":"Gleam 1.19.2","target":"erlang","mode":"compile-package --no-beam"},indent=2))
PY
(cd /tmp/cg-generated && cg init --yes /tmp/cg-generated) > "$results/generated-index.log" 2>&1
(cd /tmp/cg-generated && cg status --json /tmp/cg-generated) > "$results/generated-status.json"
(cd /tmp/cg-generated && cg files --json) > "$results/generated-files.json"
for sym in 'fixture::aliased/1' 'fixture::unqualified/1' 'fixture::shadow/1' 'fixture::original/1' 'scope_cases::later_shadow/1' 'scope_cases::nested_shadow/1' 'scope_cases::branches/1' 'scope_cases::unicode/1'; do
  name=$(printf '%s' "$sym" | tr '/:' '_')
  set +e
  (cd /tmp/cg-generated && cg callees "$sym" --limit 100 --json) > "$results/callees-$name.json" 2> "$results/callees-$name.stderr"
  rc=$?
  set -e
  printf '%s\t%s\n' "$sym" "$rc" >> "$results/query-receipts.tsv"
done
cp /tmp/cg-generated/.codegraph/codegraph.db "$results/generated.db"
tar -czf "$results/generated-source.tar.gz" -C /tmp/cg-generated --exclude=.codegraph .
python3 - "$results" <<'PY'
import pathlib,sqlite3,sys,json
r=pathlib.Path(sys.argv[1])
s=json.loads((r/"generated-status.json").read_text())
assert s["initialized"] and s["index"]["state"]=="complete" and s["index"]["builtWithVersion"]=="1.6.7" and s["index"]["builtWithExtractionVersion"]==30 and not s["index"]["reindexRecommended"],s
with sqlite3.connect(r/"generated.db") as d:
    assert d.execute("pragma quick_check").fetchone()[0]=="ok"
    tables=d.execute("select name,sql from sqlite_master where type='table'").fetchall()
    (r/"generated-schema.json").write_text(json.dumps(tables,indent=2))
print(s["fileCount"],s["nodeCount"],s["edgeCount"])
PY
