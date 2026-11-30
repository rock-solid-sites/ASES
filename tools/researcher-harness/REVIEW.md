---
title: Researcher Harness — Evidence Applicability and Supersession Review
version: 0.5.0
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
  - docs/standards/Documentation Standard.md
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
related_documents:
  - tools/researcher-harness/CONSOLE.md
  - tools/researcher-harness/TOPICS.md
  - tools/researcher-harness/VERIFICATION.md
last_updated: 2026-11-30
---

# Evidence applicability and supersession review

This optional substantial-research preparation step reuses the Go console's actual preflight, the upstream Knowledge Index metadata parser and public graph projection, and selected private Projektor navigation receipts. It does not select policy, judge the scientific claim, reconcile another owner's record, or authorize execution. It does not replace the task-scoped information method, introduce a second knowledge graph, or require every trivial operation to follow this procedure.

## Inspect

Use the existing authorized, trusted local checkout or byte-verified scoped object database with the selected commits and source blobs present. The GitHub connector is the default remote repository route in Chat; no native remote clone is necessary for scoped work. Do not use synthetic research data merely because remote Git transport is unavailable.

```sh
go build -o /tmp/rsrh-console tools/researcher-harness/console.go
python3 tools/researcher-harness/evidence_review.py \
  /tmp/rsrh-console . "$PACKET" "$COMPARISON_COMMIT" \
  --index "$PUBLIC_INDEX" --navigation "$TOPIC_NAV" \
  > "$INSPECTION"
```

PACKET is the existing task-scoped JSON preflight packet. COMPARISON_COMMIT is an exact available Git commit selected by the coordinator, not a moving branch, and is not established as the current governing remote baseline by this command. Verify the intended authoritative remote revisions and source applicability before actual handoff. Index and navigation arguments are optional; repeat navigation for selected relevant topics (at most twelve). Omission is explicitly reported as no graph supplied or an empty navigation scope, not proof that no conflicts or notices exist. Only use a closed trusted public index and authorized private navigation snapshots. Keep private input, review and output local or in approved private storage.

The command reruns the actual Go preflight, checks exact evidence and skill identity against the comparison baseline, reads existing metadata using the upstream parser, and reports status, authority, replacement pointers, comparison blob, warnings and allowed uses. A missing comparison path or changed blob limits use to historical context; a different skill or index blob blocks review. A historical path or historical/deprecated/archived/superseded status is never a current method. Explicit superseded_by restricts use; incoming graph supersedes, challenges and disputed assessments are surfaced as recorded relationships, preserving direction, review status and evidence references. Graph coverage shows whether each selected evidence range's underlying source has matching indexed content; a missing or mismatched graph node is not a conclusion about supersession. An incoming supersedes edge against a proposed governing source blocks review until the governing sources are resolved; candidate edges are not proof of replacement. No exhaustive reverse lookup or automatic scientific conflict detection is claimed.

The allowed use is deliberately conservative for this experimental adapter: method means governing use and requires canonical active/validated, unchanged, nonhistorical metadata with no declared replacement; experimental findings/counterexamples remain scoped; draft/protocol limits are prospective; draft claims or unspecified/unsupported metadata are context-only; historical/changed sources are historical. These are context-use restrictions, not new document lifecycle or relationship types. A current document can be wrong, and historical evidence can still be applicable to an independently established claim. The coordinator may reselect the appropriate source, range or evidence kind and reinspect, rather than bypass an inappropriate category. The paragraph and heading hints are bounded lexical suggestions, not a general Markdown parser or semantic passage ranker. Review surrounding text when it could change interpretation. The suggested range does not silently replace the original selected excerpt.

## Record review and prepare context

Inspect the actual evidence, question and qualifications; do not auto-fill a favorable review. Supply a decision JSON object with:

- InspectionSHA256: exact receipt from inspection.
- Scope: coordinator's explanation of question, covered sources/records, missing or stale coverage and known limits.
- Evidence: mapping from each inspection Evidence ID to an object with Use (one of that item's AllowedUses) and Reason (concrete applicability/limitations).
- GraphWarnings: mapping from every returned native edge ID to Use considered-with-limits and Reason, after inspecting the relevant claim/relationship. Do not equate a candidate relationship with a scientific verdict.
- PendingNotices: mapping from each grouped notice ID to Use outside-scope and Reason only when it genuinely does not affect the active question. If it affects the question, stop that affected work, consult the exact source, reconcile at the existing owner, refresh the navigation and reinspect. No self-declared reconciliation is accepted here. Unrelated work is not blocked by a pending notice.

Use an empty mapping for a genuinely empty returned set. A nonempty rationale is a declared coordinator judgment, not mechanically verified truth. Explicitly inspect graph and metadata coverage; the tool cannot establish whether the selected scope is complete. Change any source selection or question only by rerunning inspection and review.

```sh
python3 tools/researcher-harness/evidence_review.py \
  /tmp/rsrh-console . "$PACKET" "$COMPARISON_COMMIT" \
  --index "$PUBLIC_INDEX" --navigation "$TOPIC_NAV" \
  --decisions "$DECISIONS" > "$REVIEWED_CONTEXT"
python3 tools/researcher-harness/test_evidence_review.py "$INSPECTION" "$DECISIONS"
```

The confirmation command recomputes inspection, checks its SHA-256 against the provided receipt and validates exact disposition keys, uses and nonempty reasons. Exit 2 and no Context means blocked or failed. Exit 0 with coordinator-review-recorded means a review was structurally recorded for these exact inspected inputs; execution always remains not-authorized-by-console. The compact output retains task, selected comparison/checkpoint, skill identity, original excerpt locations and text, use/reason, source status/authority, selected graph coverage/warnings and related-work dispositions. Historical and context-only records are separated from Evidence in NonGoverningContext. Preserve the inspection and decision receipts where recovery requires them. No automatic launch, source modification, tracker update, policy adoption or scientific certification follows.

## Qualification and limits

The actual three-document substrate replay and two real selected topic snapshots were reviewed using exact upstream implementations. A real historical navigation document and draft protocol were used as controls. A deliberately changed source commit and an altered copy of the real graph provided isolated negative controls; no real source, database or pending notice was mutated. The [verification record](VERIFICATION.md) states the exact identities and outcomes.

The adapter uses Python only to reuse the existing Python indexer/graph functions and invoke the unchanged Go console. It is an experimental read-only compatibility layer, not a new index implementation or security boundary. Trust the local executable, Git environment and authorized snapshots. Direct connector authentication/automatic transfer, full checkout, complete portfolio coverage, semantic review quality and live researcher execution remain unqualified. The review is procedural and scoped, not independent assurance. Do not call the output ready to execute.
