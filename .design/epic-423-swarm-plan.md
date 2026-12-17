# EPIC 423 Swarm Plan

Historical plan: the coordination layer was driving the fork CLI (S2), and the plan required verification against OpenCode 2 beta (S1) before any retirement decision. The related context document was `.design/epic-423-swarm-replan.md`.

## Requirements

### Phase 1: Documentation Integrity System (sequential)

The proposed phase covered a documentation graph and citation scan; a validator for cited paths and sections; freshness propagation from edited source documents to dependents; a consult gate for issue #387; and authority tracing from derived claims to canonical parents. Acceptance examples included four reported documentation issues: a missing fork-runbook target cited by the wrapper, a permissions page declaring itself stale, a stale Git claim in auditor kickoff text, and mismatched heading structure in a knowledge page versus the installed fork parser. The graph was also to distinguish citations that were phantom when written from those still phantom at present; the plan cited the Failure Matrix/playbook example dated 2026-08-18. These were requirements and examples, not evidence that the validators or fixes were completed.

### Phase 2: Foundation Probes (sequential)

The planned probes were to inventory tools and drift from TOOLING.md for issue #354; test whether the coordination layer could drive OpenCode 2 beta headlessly; map credential/config conflicts across binaries; establish storage retention and growth semantics for issue #419 option A; and reconstruct the fork runbook from session history using the EPIC #396 method and `scripts/session-union.py`. The interop probe was explicitly a prerequisite to retirement logic, not a completed result.

### Phase 3: Tooling Inventory and Relevance Map (parallel)

The plan called for classifying custom tools by S1/S2/S3 and working, suspect, broken, or superseded status, including hardcoded paths for migration checklist M1. It also proposed mapping every open issue by surface applicability and sensitivity to fork retirement, identifying evidence-based close candidates, and reusing issue #432 categorization and issue #420 W2 findings.

### Phase 4a: Parity Probes - Fork Deltas (parallel)

Four proposed behavioral checks covered the v2 turn-level idle guard (D2), consumption-deadlock pattern (D3), non-SSE body deadline (D1), and bounded-retry semantics (remaining D4).

### Phase 4b: Surface Probes (parallel)

Proposed checks covered timeout-option survival under the S1 schema; write-path exposure at the execute-sandbox boundary given the guard's absence; project-level markdown-agent discovery; hot-reload scope for definitions and registry (with permissions described as already confirmed hot-reloading); db-path override availability as a precondition for issue #419 option C; catalog parity among models.dev, Zen API, and S1 picker ordering; and issue #387 consult-gate implementation across dispatch surfaces.

### Phase 5: Fork Verdict Closeout (sequential)

The proposed closeout would combine Phase 4a results with issue #427's matrix in a per-delta retire/keep/conditional verdict table. If retirement proved viable, the plan called for a retirement runbook to replace the missing fork document; otherwise, it called for a keep decision with dated reevaluation triggers. It also left issue #419 option A's freeze-then-merge versus periodic-schedule choice to be resolved, with multi-verifier planning per the tiered-verification doctrine.
