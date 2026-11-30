---
title: Researcher Harness — Topic and Relationship Navigation
version: 0.4.0
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
related_documents:
  - tools/researcher-harness/CONSOLE.md
  - tools/researcher-harness/VERIFICATION.md
  - docs/research/Cross-Project Knowledge Index - Minimal Schema and Integration Boundaries.md
  - scripts/knowledge_index/TECHNICAL.md
last_updated: 2026-11-30
---

# Topic and relationship navigation

Two complementary read-only routes reuse existing owners: Projektor for live topic/issue/wiki navigation, and the experimental Knowledge Index for public research source relationships. Neither creates an independent topic register, graph store, new relationship vocabulary or authorization boundary.

## Coordinator-side live topic navigation

Use the existing authorized Projektor connector, in the workspace that owns the project:

1. Search with `search_wiki` (task-relevant terms, appropriate project filter, bounded results); select the relevant topic rather than loading every matching page. Search results are pointers and ranking, not evidence.
2. Obtain the full selected `get_wiki_page` result and its native page ID, slug, status, content, revisionId, totalChars and contentTruncated. Resolve pagination if necessary; do not pass a partial section as a full page.
3. Obtain `get_backlinks` for that page and `list_issue_links` for the relevant, already identified issue. Keep backend link IDs and effective relationship types. Do not infer a page-to-issue identity from similar titles.
4. Pass selected authorized results into the private local adapter; keep private snapshots and their output in approved transient or private storage. Never publish them, their private graph topology, or connector credentials into public ASES.

The adapter accepts a JSON object with Page (the selected complete page fields above), Backlinks (native linkId, pageId, slug, title), IssueRef (source issue ref), and IssueLinks (native id, type, linkedIssueId, linkedIssueTitle, linkedIssueProjectKey, linkedIssueNumber, createdAt). Empty arrays are allowed. The coordinator supplies the connector results; the local command does not authenticate to or call the connector automatically. Page content length is checked against the returned UTF-16 totalChars for the observed API shape; a null revision remains null and a SHA-256 receipt identifies the observed text, not a server-side immutable revision. The separately retrieved responses do not establish a transactional snapshot or currentness at a later time.

From the ASES checkout:

```sh
go build -o /tmp/rsrh-topic-navigation tools/researcher-harness/topic-navigation/main.go
/tmp/rsrh-topic-navigation < private-topic-snapshot.json > private-navigation.json
go test -v tools/researcher-harness/topic-navigation/main.go tools/researcher-harness/topic-navigation/main_test.go
```

Output preserves backlinks and effective issue-link types separately. It also extracts literal same-workspace wiki URLs and ASES Git Markdown/directory links from the selected page (line numbers in that page), distinguishing full-commit pointers from mutable references; they are **unverified** pointers, not accepted evidence. Explicit related-work pending notices matching the existing pilot's visible marker format are surfaced verbatim; inspect the owner record and its source/revision before advancing affected work. No reconciliation is automatically performed. The scanner recognizes a bounded link/marker subset, not general Markdown or every possible related-work notation; unrecognized links are not proof of absence. Per-category limit 32, input 256 KiB; check truncation. A page status label is not freshness or correctness. Use live connector tools to resolve any wiki/issue pointers.

## Relationship-guided document discovery

Use the existing authorized closed public-only Knowledge Index snapshot and a native node ID (for example a result's ID from the existing lexical adapter). The [graph bridge](graph_bridge.py) directly imports the upstream `public_projection` and `neighborhood` functions. It expands one hop in both directions, preserving the original edge direction, relation, review_status, assessment and evidence_refs, plus induced edges between retained neighbors. It does not traverse transitively or infer new relations. The seed plus at most 12 neighbors and 32 relationships are returned; source-only ASES Markdown hits reuse the existing `index_bridge.export` digest/visibility contract. The passage hint is used by the downstream excerpt selector, **not** a keyword filter for finding neighbors.

```sh
python3 tools/researcher-harness/graph_bridge.py /tmp/ases-public.sqlite "$SEED_ID" 'dual rail OR transition' > /tmp/rsrh-relationships.json
python3 -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["IndexExport"]))' < /tmp/rsrh-relationships.json > /tmp/rsrh-related-hits.json
/tmp/rsrh-console discover . "$ASES_COMMIT" /tmp/rsrh-related-hits.json
cd tools/researcher-harness
python3 -m unittest -v test_graph_bridge.py
```

Set SEED_ID to an actual existing public node ID and ASES_COMMIT to the appropriate full locally available Git commit. Keep the original relationship report alongside discovery. Non-document nodes remain navigation only. If the lexical excerpt selector cannot find a passage, inspect the source pointer manually; a relationship alone does not establish a suitable excerpt. For Projektor source pointers, resolve a moving ref or select files in a pinned directory, retrieve exact Git source, and choose a bounded range. Then use the existing [preflight packet](CONSOLE.md) with explicit Kind and Applicability. Keep source qualifications and counterexamples visible. Do not infer adoption, causal influence or proof from candidate edges or issue links.

The original graph functions open ordinary SQLite connections; use a closed, trusted disposable snapshot, never a shared service or hostile database. Public labels and projection filters are not access controls. No private source import, publication, write-back, new service, model launch or permission is implemented. The Python bridge is bounded compatibility glue to the upstream experimental Python API; no new index implementation.

## Qualification boundary

The full selected real-data path passed in Chat: actual Projektor snapshots, native topic navigation, actual upstream indexer build with identity registry on three byte-verified original research documents, native graph export, Go discovery and preflight with both historical skill receipts. No reconstructed graph was used in this replay. The original full ASES commit objects are not locally available; the test used a separately identified disposable local replay commit. Automated connector transport, full-checkout replay and broader retrieval adequacy remain unqualified. Prefer actual source versions and execution paths for nondestructive verification; synthetic fixtures are appropriate for isolated negative controls, not a substitute for this integration. See [verification](VERIFICATION.md). The next useful refinement is explicit coordinator applicability and supersession review, with scoped passage selection and qualification against larger real research sets.
