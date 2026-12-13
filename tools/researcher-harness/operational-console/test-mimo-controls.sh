#!/bin/sh
set -eu
cd "$(dirname "$0")"
f=$(mktemp); trap 'rm -f "$f"' EXIT
cat > "$f" <<'JSON'
{"assignments":[{"id":"a","owner":"issue:a","task":"Build A"}],"snapshot":{"as_of":100,"rows":[{"id":"a","activity":"running"}]},"notes":[{"assignment_id":"a","ref":"note:a","role":"builder","body":"Original note"}]}
JSON
project() { jq -c --arg role builder --arg target a --argjson now 160 --argjson ttl 60 -f "$1"; }
# Reproduce original defects before asserting the corrected behavior.
project role-console.jq < "$f" | jq -e '.assignments[0].observation|.snapshot_at==100 and .evaluated_at==160 and .ttl_seconds==60 and .row_present==true and .availability=="stale"' >/dev/null
jq '.snapshot.rows=[]' "$f" | project role-console.jq | jq -e '.assignments[0].observation|.row_present==false and .availability=="stale" and .facts==null' >/dev/null
reject() { if jq "$1" "$f" | project role-console.jq > /dev/null 2>&1; then exit 1; fi; }
reject '.notes += [.notes[0]]'
reject '.notes[0].body="  "'
reject '.assignments=["a"]'
reject '.snapshot.rows=[1]'
reject '.notes=["note"]'
printf '%s\n' '7 MiMo regression controls passed.'
