---
title: Researcher Harness — Local Context and Preparation Console
version: 0.5.5
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
  - docs/methodology/AI Orchestration Guide.md
related_documents:
  - tools/researcher-harness/VERIFICATION.md
  - tools/researcher-harness/TOPICS.md
  - tools/researcher-harness/REVIEW.md
  - tools/researcher-harness/OPERATIONS.md
  - scripts/knowledge_index/README.md
last_updated: 2026-12-15
---

# Local context and preparation console

This implementation guide describes one experimental Research Console realization. The [general Console concept](../../docs/methodology/AI%20Orchestration%20Guide.md#console) and [role-specific specialization](../../docs/methodology/AI%20Orchestration%20Guide.md#role-specific-consoles) are defined in the ASES methodology. Console capabilities do not constitute model or Agent identity, authority, or evidence of automatic enforcement.

The first bounded console slice makes source-pinned context assembly repeatable. It accepts a coordinator-selected task view and produces bounded exact evidence excerpts, skill identity receipts and a preparation report. It is not a search engine, policy selector, model launcher or security boundary. The existing Git repository and Knowledge Index retain their roles. Discovery can now consume the existing Knowledge Index search contract. Semantic selection remains the coordinator's responsibility; the console never silently chooses an alternative revision. Apply the current [research relevance procedure](OPERATIONS.md#research-relevance-and-abstraction-boundaries) during preparation and resume: identify the parent objective, in-scope question and trusted boundaries. This is coordinator/researcher judgment, not a new mandatory JSON field or a claim that the mechanical preflight checks semantic scope.

## Initial and supplemental evidence

The prepared packet is the initial working set, not a fixed knowledge-access boundary. Choose governing contracts and directly relevant primary findings, including their quantified premises and limits, before minimizing text. Include a compact set of useful historical pointers or a statement of material missing evidence rather than speculative summaries. The Researcher may request an older result using the substantive question alone. Follow the [demand-driven evidence retrieval procedure](OPERATIONS.md#demand-driven-evidence-retrieval): the coordinator resolves sources, checks applicability and supplies an exact bounded increment through the existing handoff route. Keep the source receipt and retrieval history externally. The existing excerpt, packet and review limits apply per selected increment, not as a cap on all future research access. A necessary larger context can be explicitly justified; omission of assumptions is not minimization. No new database, automatic retrieval service or live interruption capability is claimed. The textual support/return route at native continuation boundaries has been exercised; delivery into an uninterrupted active turn is separately qualified.

## Observation and preservation

For sustained research, do not include a periodic researcher checkpoint requirement in the prepared task. The coordinator observes emitted outputs and authorized artifact state, while the controller maintains session/turn identity, lifecycle receipts, source/assignment provenance and verified publication through the existing [recovery operation](RECOVERY.md). Preserve incomplete and provisional material without asserting scientific completion or access to unexpressed reasoning. Interrupt only for a substantive request, scope/authority decision, genuine completion, or a natural-boundary preservation exception justified by material loss risk. Do not send routine feedback or checkpoint receipts into the researcher context. This is the current operating policy; the native CLI stream and external publication have been exercised, not a fully integrated live observer or automatic publication service.

## Use

From an authorized, trusted local SHA-1 Git checkout with all selected objects already present, using Go 1.23.2 (tested), Git 2.47.3 (tested) and no Go modules or third-party dependencies:

```sh
go build -o /tmp/rsrh-console tools/researcher-harness/console.go
/tmp/rsrh-console . tools/researcher-harness/fixtures/clockless-context.json
go test -v tools/researcher-harness/console.go tools/researcher-harness/console_test.go tools/researcher-harness/discovery_test.go
```

Build output is disposable. The example is a historical context replay, not a live assignment. Its exact source revisions and ranges were inspected through the GitHub connector; execution against the real ASES clone remains unqualified. Local network access failed; subsequent runs used byte-verified original research files and skills transferred via the GitHub connector into a disposable partial Git repository. The complete original commit objects remain unavailable locally. Use a fresh verified governing-skill baseline for actual handoffs rather than reusing the example's historical skill revision.

## Discover evidence using the existing Knowledge Index

Use an authorized, closed, disposable public-only ASES index snapshot built with the existing [Knowledge Index prototype](../../scripts/knowledge_index/README.md). For a selected public checkout and already verified commit, use the existing prototype's documented build procedure; do not rebuild or mutate its source database through the harness. The snapshot must not be changed concurrently. Do not import private archives or Work Notes. Visibility labels are not access controls.

```sh
python3 tools/researcher-harness/index_bridge.py /tmp/ases-public.sqlite 'physical destination' > /tmp/rsrh-index-hits.json
/tmp/rsrh-console discover . "$ASES_COMMIT" /tmp/rsrh-index-hits.json
```

Set `ASES_COMMIT` to the exact full locally available 40-hex commit, not main or HEAD. The bridge imports the existing Python indexer's `query` function and exports up to 12 public ASES Markdown document hits with their indexed SHA-256 content fingerprints; it reads an existing snapshot and creates no new index. The existing query API itself returns all matches before the adapter caps the export. The supplemental lookup is read-only, but the original query API uses a normal SQLite connection; use a closed, trusted disposable snapshot, not a shared writable service or hostile database. Python is retained solely as thin compatibility glue to the existing experimental implementation; the harness console remains Go.

The Go console verifies each hit against Git objects at the selected commit, including the indexer's UTF-8/universal-newline digest convention (not a commit hash), checks the exact repository path, and proposes a bounded lexical excerpt (at most five lines before shrinking for the byte limit). It returns the exact blob, line range, text and per-hit status or reason. Changed content, foreign paths, missing files, and unsupported/unmatched content cannot supply candidate excerpts. The original title and ID are index metadata, not verified semantic identity. The digest establishes normalized content correspondence, not indexing history, provenance authority or scientific validity. Discovery's exit 0 means the report was produced; inspect individual statuses and truncation even when there are no usable candidates. Query terms and excerpts are not semantic retrieval or completeness guarantees.

Copy only accepted candidate locations into the existing preflight packet's Evidence entries, with explicitly reviewed Kind and Applicability. Inspect surrounding passages, conflicting evidence and supersession where needed. The console does not auto-accept discoveries. [Topic and relationship navigation](TOPICS.md) adds native Projektor connector snapshot projection and an existing public graph-neighborhood bridge. Coordinator selects and resolves pointers; archival source selection remains with existing owners. No new database, connector authentication path, automatic policy selection or execution authority.

```sh
cd tools/researcher-harness
python3 -m unittest -v test_index_bridge.py
```

The initial synthetic contract test was followed by a successful actual upstream indexer and real research-data replay in Chat. The three research files, actual indexer and identity registry, and skill snapshot were fetched at pinned source revisions through the GitHub connector, transferred into a disposable partial repository and byte-verified. Actual query, discovery, preflight and stale-source negative checks passed. Native Git remote access is unavailable in the package-only Chat container; use the connector route rather than substituting synthetic research. The replay commit is local, not the original remote commit; complete checkout and broader retrieval-quality qualification remain open. See [verification](VERIFICATION.md#actual-research-and-upstream-integration-replay--2026-11-30).

## Review the selected evidence

For substantial research preparation, the [evidence review adapter](REVIEW.md) reruns actual preflight, inspects source metadata and comparison identities, surfaces selected graph warnings and pending related work, and records explicit applicability decisions bound to the inspection digest. It does not establish source completeness or actual scientific/policy authority. Historical/context-only entries are separated from reviewed evidence. The actual real-data reviewed-context replay passed; next qualify the real intended researcher workspace and current source selection.

## Packet semantics

The minimal JSON input contains question, outcome, stop, destination, full commit checkpoint, full commit skill baseline, selected skill names with coordinator-declared read-apply disposition, evidence ranges with full commit/path, evidence kind and applicability, checks, capabilities, authority and assumptions. See [example packet](fixtures/clockless-context.json). This is one experimental representation for a substantial research task, not a new universal ASES handoff format. It is for researcher preparation, not independent reviewer context selection. The existing task-scoped method controls source admission and disclosure.

An accepted packet has nonempty required fields and locally resolvable exact sources, selected skill entries in the pinned current index and corresponding regular files at that revision. The checkpoint must be an existing full commit. Neither checkpoint existence nor baseline membership proves remote publication or present-day policy. Skill selection completeness, actual reading, actual authority, admissibility, source applicability and capability qualification remain coordinator judgments with explicit supporting records. Do not treat an attestation or nonempty string as proof. No actual launch is performed or authorized.

For the researcher default, evidence kinds are finding, counterexample, limit and method (builder: method, finding, limit; auditor: finding, counterexample, limit); they are labels supplied by the coordinator, not assessed truths. Sources use exact repository-relative regular-file paths, 1-based inclusive lines (maximum 80 per excerpt), 8 KiB per excerpt, 24 KiB combined, at most 8 skill selections and 12 evidence ranges for the researcher default (builder 4/8, auditor 3/6). The packet cap is 32 KiB; inspected source text cap is 1 MiB. This intentionally limits unnecessary context. Output reports exact Git blob IDs and excerpts; no working-tree reads for evidence. Source text is data, not authority. A selected range may omit qualifications; the coordinator must inspect its adequacy and contradictory evidence.

Exit 0 means mechanically-checked, not readiness or scientific acceptance; exit 2 means blocked preparation with issues, other nonzero exits are input/usage/output failure. Execution always reports not-authorized-by-console. There is no status mutation, remote Git operation, proof execution or delegation. The existing command wrapper remains separate.

## Selectable role profiles

The packet may name one compiled preparation profile in an optional `Profile` string; omission or JSON null keeps the historical `researcher` default. The report echoes the requested/resolved `Profile` and records each accepted override in `Overrides`; a receipt's `Applied` list names only changes that actually took effect.

| Profile | Required fields | Evidence kinds | Max skills | Max evidence ranges |
|---|---|---|---|---|
| `researcher` (default) | Question, Outcome, Stop, Destination, Checkpoint, Checks, Capabilities, Authority, Assumptions | finding, counterexample, limit, method | 8 | 12 |
| `builder` | Question, Outcome, Stop, Destination, Checkpoint, Checks, Capabilities, Authority | method, finding, limit | 4 | 8 |
| `auditor` | Question, Outcome, Stop, Destination, Checkpoint, Checks, Authority, Assumptions | finding, counterexample, limit | 3 | 6 |

Every profile still requires an exact full-commit Checkpoint and SkillRevision; profile selection never relaxes revision checks. An explicitly empty or unknown profile name blocks preparation.

`Overrides` is an optional array of coordinator rules applied in order. Each rule has a unique nonempty `RuleID`, a nonempty `Scope` label, and optional `Required` (`Add`/`Remove` field names), `Evidence` (`Add`/`Remove` kinds), `MaxSkills` and `MaxEvidence` limits:

```json
"Profile": "builder",
"Overrides": [{
  "RuleID": "R-context-1",
  "Scope": "assignment:example",
  "Authority": "Coordinator narrowed this assignment within its grant",
  "Required": {"Add": ["Assumptions"], "Remove": ["Capabilities"]},
  "Evidence": {"Remove": ["method"]},
  "MaxSkills": 2,
  "MaxEvidence": 4
}]
```

```json
"Profile": "auditor",
"Overrides": [{
  "RuleID": "R-counterexample-1",
  "Scope": "assignment:example",
  "Authority": "Coordinator requested counterexample-focused review",
  "Evidence": {"Remove": ["finding"]},
  "MaxEvidence": 4
}]
```

Narrowing rules: a rule ID may appear once; every rule needs nonempty `Authority` text, including one that only adds a requirement; `Required.Add` must name a scalar packet field the console checks (`Question`, `Outcome`, `Stop`, `Destination`, `Checkpoint`, `SkillRevision`, `Checks`, `Capabilities`, `Authority`, `Assumptions`); `Required.Remove` may not remove the floor `Question`, `Outcome`, `Stop`, `Destination`, `Checkpoint` or `Authority`, and must name a field required in the effective profile; `Evidence.Add` is always rejected and `Evidence.Remove` must name a kind present in the effective kind set; `MaxSkills`/`MaxEvidence` must be 1..the profile's base value and can never raise it (multiple limits take the minimum, and only an actual lowering is receipted as applied). A field may not be both added and removed by one rule.

`Authority` and profile text are recorded declarations, not permission. `Execution` remains the literal `not-authorized-by-console` for every profile and override; tool access, credentials, filesystem and host effects are enforced elsewhere.

## Scope and implementation choice

A small Go standard-library program wraps native Git rather than rewriting the Knowledge Index, changing the existing Bash tool runner, or creating a daemon or persistent state. Go is available in the test environment and in the project's approved language set; the compiled command is independently runnable. State-model assessment: not applicable to this read-only transformation (no durable lifecycle or authority transition). Trust the local Git environment, executable, object store and coordinator-provided packet; no untrusted repository or partial clone, remote authentication, confidentiality filter or hostile filesystem guarantee. Use an offline, authorized workspace; the program requests no fetch and sets no-lazy-fetch, no prompt and no optional locks, but is not network confinement. Each Git invocation is time-limited, not an aggregate job deadline. JSON decoding rejects unknown fields/trailing documents and caps bytes; duplicate member names are interpreted by Go's decoder and not independently rejected. This is not an untrusted public-input API.

Next bounded work: replay the full original ASES fixture in the intended workspace (the bounded real-source and actual-indexer integration already passed); the complete selected graph-to-preflight path has passed with real data; qualify the actual intended workspace and broader corpus; initial applicability/supersession review passed on selected actual data; improve skill selection completeness without duplicating policy, and qualify local mathematical tools. Keep actual proof statement equivalence and delegation separately qualified. The [P3 checkpoint operation](RECOVERY.md#p3-implemented-slice--v083) has a separately qualified controller-side connector route, not a general capability of this local preparation command. Receiving integration and automatic tracker mutation are not qualified. No new model, provider, service or experiment follows from this tool.

