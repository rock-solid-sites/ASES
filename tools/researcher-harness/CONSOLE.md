---
title: Researcher Harness — Local Context and Preparation Console
version: 0.2.0
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
related_documents:
  - tools/researcher-harness/VERIFICATION.md
  - tools/researcher-harness/OPERATIONS.md
  - scripts/knowledge_index/README.md
last_updated: 2026-11-30
---

# Local context and preparation console

The first bounded console slice makes source-pinned context assembly repeatable. It accepts a coordinator-selected task view and produces bounded exact evidence excerpts, skill identity receipts and a preparation report. It is not a search engine, policy selector, model launcher or security boundary. The existing Git repository and Knowledge Index retain their roles. Source discovery and semantic selection happen upstream; the console never silently chooses an alternative revision.

## Use

From an authorized, trusted local SHA-1 Git checkout with all selected objects already present, using Go 1.23.2 (tested), Git 2.47.3 (tested) and no Go modules or third-party dependencies:

```sh
go build -o /tmp/rsrh-console tools/researcher-harness/console.go
/tmp/rsrh-console . tools/researcher-harness/fixtures/clockless-context.json
go test -v tools/researcher-harness/console.go tools/researcher-harness/console_test.go
```

Build output is disposable. The example is a historical context replay, not a live assignment. Its exact source revisions and ranges were inspected through the GitHub connector; execution against the real ASES clone remains unqualified. Local network access failed, so the tested console ran against temporary real Git repositories with synthetic evidence. Use a fresh verified governing-skill baseline for actual handoffs rather than reusing the example's historical skill revision.

## Packet semantics

The minimal JSON input contains question, outcome, stop, destination, full commit checkpoint, full commit skill baseline, selected skill names with coordinator-declared read-apply disposition, evidence ranges with full commit/path, evidence kind and applicability, checks, capabilities, authority and assumptions. See [example packet](fixtures/clockless-context.json). This is one experimental representation for a substantial research task, not a new universal ASES handoff format. It is for researcher preparation, not independent reviewer context selection. The existing task-scoped method controls source admission and disclosure.

An accepted packet has nonempty required fields and locally resolvable exact sources, selected skill entries in the pinned current index and corresponding regular files at that revision. The checkpoint must be an existing full commit. Neither checkpoint existence nor baseline membership proves remote publication or present-day policy. Skill selection completeness, actual reading, actual authority, admissibility, source applicability and capability qualification remain coordinator judgments with explicit supporting records. Do not treat an attestation or nonempty string as proof. No actual launch is performed or authorized.

Evidence kinds are finding, counterexample, limit and method; they are labels supplied by the coordinator, not assessed truths. Sources use exact repository-relative regular-file paths, 1-based inclusive lines (maximum 80 per excerpt), 8 KiB per excerpt, 24 KiB combined, at most 12 evidence ranges and 8 skill selections. The packet cap is 32 KiB; inspected source text cap is 1 MiB. This intentionally limits unnecessary context. Output reports exact Git blob IDs and excerpts; no working-tree reads for evidence. Source text is data, not authority. A selected range may omit qualifications; the coordinator must inspect its adequacy and contradictory evidence.

Exit 0 means mechanically-checked, not readiness or scientific acceptance; exit 2 means blocked preparation with issues, other nonzero exits are input/usage/output failure. Execution always reports not-authorized-by-console. There is no status mutation, remote Git operation, proof execution or delegation. The existing command wrapper remains separate.

## Scope and implementation choice

A small Go standard-library program wraps native Git rather than rewriting the Knowledge Index, changing the existing Bash tool runner, or creating a daemon or persistent state. Go is available in the test environment and in the project's approved language set; the compiled command is independently runnable. State-model assessment: not applicable to this read-only transformation (no durable lifecycle or authority transition). Trust the local Git environment, executable, object store and coordinator-provided packet; no untrusted repository or partial clone, remote authentication, confidentiality filter or hostile filesystem guarantee. Use an offline, authorized workspace; the program requests no fetch and sets no-lazy-fetch, no prompt and no optional locks, but is not network confinement. Each Git invocation is time-limited, not an aggregate job deadline. JSON decoding rejects unknown fields/trailing documents and caps bytes; duplicate member names are interpreted by Go's decoder and not independently rejected. This is not an untrusted public-input API.

Next bounded work: verify the real ASES fixture in the intended workspace; connect existing source discovery to selected ranges and add an explicit applicability/supersession review step, improve skill selection completeness without duplicating policy, and qualify local mathematical tools. Keep checkpoint automation, tracker mutation, actual proof statement equivalence and delegation separately qualified. No new model, provider, service or experiment follows from this tool.

