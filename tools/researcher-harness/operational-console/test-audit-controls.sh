#!/bin/sh
set -eu
cd "$(dirname "$0")"
f=$(mktemp); trap 'rm -f "$f"' EXIT
cat > "$f" <<'JSON'
{"assignments":[{"id":"a","task":"Build A","documents":["A spec"]},{"id":"b","task":"Build B","documents":["B spec"]}],"snapshot":{"as_of":100,"rows":[{"id":"a","activity":"unknown","execution":"unknown","result":"available","flags":[{"code":"CHECK_OBSERVATION"}]},{"id":"b","activity":"running","flags":[]},{"id":"foreign","activity":"running"}]},"notes":[{"assignment_id":"a","role":"builder","ref":"a-note","body":"Original note A"},{"assignment_id":"b","role":"builder","ref":"b-note","body":"Original note B"},{"assignment_id":"a","role":"coordinator","ref":"c-note","body":"Coordinator original"},{"assignment_id":"foreign","role":"builder","ref":"x-note","body":"Foreign note"}]}
JSON
project() { jq -c --arg role "$1" --arg target "$2" --argjson now "$3" --argjson ttl 60 -f role-console.jq "$f"; }
project builder a 120 | jq -e '(.assignments|length)==1 and .assignments[0].assignment.documents==["A spec"] and .assignments[0].observation.facts.activity=="unknown" and (.original_process_notes|length)==1 and .original_process_notes[0].ref=="a-note" and .authority=="not-granted-by-console" and (has("input_diagnostics")|not)' >/dev/null
project coordinator '' 120 | jq -e '(.assignments|length)==2 and (.original_process_notes|length)==3 and .input_diagnostics=={"unbound_note_count":1,"unbound_observation_count":1}' >/dev/null
project builder a 159 | jq -e '.assignments[0].observation.availability=="supplied"' >/dev/null
project builder a 160 | jq -e '.assignments[0].observation.availability=="stale" and .assignments[0].observation.facts.result=="available"' >/dev/null
project builder a 99 | jq -e '.assignments[0].observation.availability=="future"' >/dev/null
if project coordinator a 120 >/dev/null 2>&1; then exit 1; fi
if project builder x 120 >/dev/null 2>&1; then exit 1; fi
if project builder a 120.5 >/dev/null 2>&1; then exit 1; fi
jq '.snapshot.rows=[]' "$f" | jq -c --arg role builder --arg target a --argjson now 120 --argjson ttl 60 -f role-console.jq | jq -e '.assignments[0].observation.availability=="missing" and .assignments[0].observation.facts==null' >/dev/null
if jq '.snapshot.rows += [.snapshot.rows[0]]' "$f" | jq -c --arg role coordinator --arg target '' --argjson now 120 --argjson ttl 60 -f role-console.jq >/dev/null 2>&1; then exit 1; fi
printf '%s\n' '10 audit controls passed.'
