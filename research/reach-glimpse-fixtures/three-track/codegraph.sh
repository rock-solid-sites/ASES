#!/usr/bin/env bash
set -euo pipefail
repo="$PWD"
research="$repo/research/reach-glimpse-fixtures"
results="$repo/results/codegraph"
mkdir -p "$results" /tmp/cg-source /tmp/cg-generated /tmp/cg-home /tmp/cg-tmp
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
(cd "$source" && cg init --yes "$source") > "$results/native-index.log" 2>&1
(cd "$source" && cg status --json "$source") > "$results/native-status.json"
(cd "$source" && cg files --json) > "$results/native-files.json"
cp "$source/.codegraph/codegraph.db" "$results/native.db"
(cd "$source" && gleam build --target erlang) > "$results/gleam-build.log" 2>&1
find "$source/build" -type f -name '*.erl' | sort > "$results/generated-paths.txt"
python3 - "$source" /tmp/cg-generated "$results" <<'PY'
import pathlib,shutil,sys,hashlib,json
s,g,o=map(pathlib.Path,sys.argv[1:])
inventory={}
for p in sorted((s/"build").rglob("*.erl")):
    rel=p.relative_to(s/"build")
    q=g/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
    inventory[str(rel)]=hashlib.sha256(p.read_bytes()).hexdigest()
assert any(p.endswith("/fixture.erl") for p in inventory)
assert any(p.endswith("/scope_cases.erl") for p in inventory)
(o/"generated-inventory.json").write_text(json.dumps(inventory,indent=2))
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
for variant in ("native","generated"):
    s=json.loads((r/(variant+"-status.json")).read_text())
    assert s["initialized"] and s["index"]["state"]=="complete" and s["index"]["builtWithVersion"]=="1.6.7" and s["index"]["builtWithExtractionVersion"]==30 and not s["index"]["reindexRecommended"],s
    with sqlite3.connect(r/(variant+".db")) as d:
        assert d.execute("pragma quick_check").fetchone()[0]=="ok"
        tables=d.execute("select name,sql from sqlite_master where type='table'").fetchall()
        print(variant,s["fileCount"],s["nodeCount"],s["edgeCount"])
        (r/(variant+"-schema.json")).write_text(json.dumps(tables,indent=2))
PY
