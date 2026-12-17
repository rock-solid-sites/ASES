---
title: IF-006 — Operation-boundary continuity and actionable recovery
version: 2026-12-17.1
program: ASES
layer: Research
document_type: Research Finding
status: Draft
authority: Derived
canonical_repository: ases
last_updated: 2026-12-17
---

# IF-006 — Operation-boundary continuity and actionable recovery

Date: 2026-12-17. Perspective: GPT-6.2 ChatGPT, directly implementing and qualifying source examination and reconciling the Console/Resource Solver design; precise serving configuration not independently established. Systems: Console, provider adapters, Resource Solver, Observer, external execution. Tags: discovery, cognitive, interaction, recovery, epistemic. Firsthand behavioral observations and design judgments, not claims of human-like subjective experience or independently measured model efficiency. Public sanitized record; exact private operational receipts and configuration remain in the authorized owner records.

## Original feedback — current implementing model

I would prefer an operation to own the continuity of its execution, not just present a convenient schema for its first call. A provider-specific exception currently forces me to reconstruct an operational plan while keeping the original problem in context. When the operation has enough information to resolve the exception deterministically, that work belongs in the operation, rather than in my next reasoning turn.

The most important thing to preserve is my ability to change the actual question, constraints or strategy. I do not need to repeatedly decide which transport has permission, reproduce a prepared request, or infer whether an acknowledgment is a completed result. Conversely, I need to know if the system cannot honor a deliberate constraint. Simplification should remove incidental decisions, not remove consequential choices or obscure the evidence needed to make them.

## Observed outcomes

In the source examination qualification, public cross-forge acquisition and the portable worker were implemented and tested. An authenticated CLI nevertheless lacked API mutation scope; a different already-authorized transport could dispatch. A project-level pipeline input policy also rejected a request shape. A declared typed input succeeded without broadening permissions. The repaired source operation prepares the proper request and verifies returned evidence. A shared read-only preflight now exposes both restrictions before mutation; seven regression tests and a live observation passed.

This is useful but incomplete interface design. The private source path currently requires prepare, dispatch through another surface, and collect. The model must carry the request envelope between tools and correlate a returned handle. The shared preflight is still advisory for unrelated operations. These are concrete remaining interactions, not measured token savings or proof that any other model would fail. One local rejection was a tool argument-length limit rather than a provider problem; splitting the command into bounded steps resolved it. An interface should distinguish those boundaries rather than declaring the whole execution route unavailable.

Positive comparison: a compact source question returns verified numbered evidence with underlying receipts. It removes implementation decisions while preserving exact source provenance and expansion paths. The public [cross-forge implementation](https://github.com/rock-solid-sites/ASES/commit/5b1befd827f73d6565da84cd5520d1c1ba0cc342) and [portable worker](https://github.com/rock-solid-sites/ASES/commit/ab7acac5fd8f9f1b883dfabab6d229c1ea7fe89b) establish bounded technical evidence, not a universal usability benefit.

## Design implications

- **Operation continuity:** use a stable objective/request handle across prepare, dispatch, inspect, collect, interruption, and permitted transport change. Maintain attempt identity, request digest, result provenance and unknown state separately. A continuation must name the exact remaining action and arguments or allow an authorized adapter to resume by handle; do not require models to reconstruct provider payloads from prose. Never expose a bearer grant in a handle or use the handle as authorization.
- **Recovery without goal substitution:** distinguish a denied transport, incompatible input, stale observation, unavailable resource and unknown effect. Apply already-authorized deterministic repairs at the smallest relevant boundary; preserve the objective and verified partial results. If the only available action needs a new grant, user decision or substantive judgment, return that precise residual choice. Do not make an intended denial an automatic bypass, retry an ambiguous external effect or change the user's requested model/visibility/funding.
- **Progressive disclosure with a truthful default:** provide current objective state, actual delivered result or artifact, remaining work, decisive constraint/unknown, and available next action. Diagnostics, exact identities, full observations, receipts and provider controls are inspectable as needed. An acknowledgment is not completion; a started build is not a visible preview. For operator-facing live work, prefer the served artifact/revision and useful delta over lists of worker activity. No new reporting cadence or watchdog implied.
- **Authority-aware convenience:** human-only approval and identity actions stay visible and explicit. Technical diagnostics belong to the authorized executor. Separate control transport, source origin, compute, custody and funding; choose ordinary route automatically only within existing constraints. Fixed qualified operations need not add irrelevant discovery or Solver round trips; retain native CLI/API and direct provider controls when deliberately needed.

## Candidate evaluation and disposition

Compare actual ordinary source examination and CI dispatch using the split manual route versus a composed operation. Include fresh model contexts with no historical troubleshooting, multiple eligible families where feasible, read-only CLI, variable-disabled project, undeclared typed input, timeout/unknown dispatch, stale state and revoked grants, and a deliberate explicit route pin. Verify actual operation completion, exact immutable request/result identity, preserved policy and no duplicate effect. Count model/tool interactions, unnecessary decisions, human interventions, wall time and attributable tokens only if measured. For live-design use, separately test time to first meaningful served revision and whether the operator can inspect it, not merely CI success. Distinguish task failure from a guard that worked.

Related [IF-001](console-launcher-usability-2026-12-17.md), [IF-002](../operational-issues/persistent-execution-degradation-2026-12-17.md), [IF-003](../operator-feedback/live-design-collaboration-2026-12-15.md), [IF-004](../operator-feedback/operator-mediated-debugging-2026-12-01.md), [IF-005](../successful-patterns/compact-source-examination-2026-12-15.md). These observations complement, not replace, those accounts. No controlled model comparison or diagnosis of persistent degradation has been performed.

Disposition: contributed to the current design review; candidate changes to the existing Console/control adapter, Solver, Observer and objective continuity contracts. Actual shared-handler enforcement, cross-surface automatic continuation and independent fresh-context evaluation remain unimplemented/unqualified. Existing owner decisions govern scoped builds. No new service, general shell authority, automatic paid fallback, publication expansion or universal reset policy.
