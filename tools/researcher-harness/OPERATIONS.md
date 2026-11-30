---
title: Researcher Harness — Operation Card
version: 0.8.4
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
related_documents:
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
  - skills/current/README.md
last_updated: 2026-11-30
---

# Researcher operation card

This is a compact interface convention for the current local and manually supervised baseline. It is not a new startup requirement, model launcher, RPC protocol or authorization mechanism.

## Select the cheapest adequate operation

- Existing answer: inspect relevant source-pinned research, counterexamples and assumptions before recomputing. For prose use Git and the existing experimental [Knowledge Index](../../scripts/knowledge_index/README.md). For public source-code structure use the [current CodeGraph procedure](../../skills/current/codegraph-actions-repository-research/SKILL.md) where actual authorized access and CI allowance permit. Never place restricted content in public issues.
- Local computation: use Lean tactics/checks, SMT, enumeration and existing deterministic fixtures. Use `harness.sh` for standalone tool receipts or the existing native project command for more complex imports.
- Independent proof/formalization or fixture preparation: send a bounded request to the already authorized controller. Do not select or launch a different model, access credentials or build a dispatch service. Preparation is not empirical execution.
- Unresolved scientific issue: retain it for frontier reasoning. Do not spend expensive inference on routine worker repair, tool installation, polling or transport failure.

## Bounded public replay

For an already qualified public deterministic operation, use [the instrument request route](INSTRUMENTS.md) from the authorized GitHub connector. Prefer retrieving existing evidence where sufficient; replay only when it adds assurance. Three exact operations are currently available. Preserve the issue/run identity and verify the actual receipt before using the result. This does not authorize arbitrary code execution, a new experiment or model dispatch.

## Checkpoint and recovery

At material transitions verify the accepted artifact at its durable destination and retain the active question, exact source/artifact references, pending obligations and existing execution handles in the owning Work Notes record. Read it back. For an already identified public instrument request, [read-only recovery](RECOVERY.md) can recover the exact result from provider records or the retained Git receipt; it never launches another job. Unknown submission or execution is not permission to retry. A bounded controller-side [checkpoint operation](RECOVERY.md#p3-implemented-slice--v083) is qualified in Chat; direct receiving-session invocation remains open.

## Manual handoff format

Use the existing Work Notes assignment or authorized Git evidence location. Keep it minimal; reference immutable files instead of reproducing full context. Example (known theorem replay, not a live request):

```yaml
operation: prove
source: rock-solid-sites/ASES@12d010eab53142550415a097fbe63cef17178ea4
challenge: docs/research/kernel-0/substrate-reduction/proofs/StaticTransitionGraph.lean
target: transferMaintainsSingleSelection
constraints: unchanged definitions, imports, theorem statement and assumptions
acceptance: proof-only delta; exact statement and permitted axioms independently checked
stop: checked result or bounded search exhausted
destination: controller-selected authorized existing artifact location
```

The controller, not the researcher, resolves actual request revision/identity, authenticated authority, approved model/host/funding profile, resource envelope, confidentiality and receipt. Usage counters and attribution belong to the controller's private operational record, not the researcher-facing result. No automatic execution from issue prose. No model self-routing or silent fallback.

Compact result returned to researcher:

```yaml
request: existing immutable request reference
execution: settled | running | rejected | unknown
outcome: checked | counterexample | bounded-absence | unresolved | failed | proposed
claim: exact target and scope
evidence: verified artifact and checker receipt references
limits: what was not established
next: substantive unresolved question, if any
```

These are examples, not accepted evidence. Check evidence scope and scientific meaning separately from process exit or worker report. Never classify a proof of an altered claim as checked. A worker can propose a change separately, not silently apply it.

## Before a frontier session

Supply only the relevant established facts and source pins, unresolved question and task-relevant constraints, actual qualified capabilities and permitted operations. No mandatory new documents. For existing procedures follow ASES task-scoped information, experiment admission and current launch skills. Use the active controller for independent jobs, preserve request handles and collect concise results at meaningful research transitions. Manual handoff is not autonomous execution. No extra reasoning loop merely for tool polling.


## Worker/controller separation and continuation — v0.8.2 candidate

Use the existing Work Notes assignment body as the worker-facing task view; the launch message is a pointer to that issue. Store controller-only launch settings, model/provider selection, entitlement, allowance, external duration, reset, account telemetry and actual usage separately in the owning coordination record. Do not append controller state to the worker prompt or ask the worker to establish its own model identity, usage, elapsed time or billing. A duration or resource constraint appears in the task view only if it is intrinsic to the work (for example, the timeout of an authorized deterministic instrument). No claim of confidentiality from prompt separation: the worker may have access to coordination records; do not direct it to unrelated metadata, and keep sensitive material in its approved access boundary.

Strategy and researchers/builders share scientific judgment and implementation decisions. Strategy owns conceptual blocker disposition and research direction; orchestration owns dispatch, resource coordination, monitoring, external stopping and recovery. Researchers/builders own practical blocker resolution and escalation of fundamental issues. For each launch the caller chooses allowance-driven, duration-driven or bounded-work execution (with applicable authority and external resource limits). All modes permit early genuine completion or required escalation. An external exhaustion/interruption is not a scientific result or completion; preserve the last verified checkpoint and resume under fresh authorization. Do not require a worker to predict an external stop or generate a closing response before it.

The prepared assignment identifies the current decision and a small set of promising independent or dependent successor obligations, including relevant source pins, assumptions and open evidence. They are starting points, not a compulsory task graph or limit on discovery. On practical friction, repair or use an authorized alternate route if useful. If a missing prerequisite affects one obligation, retain the exact missing premise and request the needed evidence/check through the existing Work Notes record, then continue independent valid work. If a credible finding calls a fundamental premise, objective or applicable authority into question, halt affected research and ask strategy for clarification; do not silently substitute a premise. When no useful authorized path remains, report the substantive blocker or genuine completion. Do not treat an unadmitted experiment as permission to execute it.

**Field case:** WNRSRH-3 uses one issue pointer, a compact source-pinned continuation from PR144/143, and successor obligations for phase receipts, occurrence identity, witness retirement and protected read-port composition. Physical comparator qualification was initially described as a parked implementation prerequisite; operator subsequently clarified that electrical qualification is outside ASES, not a pending research obligation. The worker used the handoff and pursued successor deductions, but drifted into physical questions before escalation. See the [retrospective](../../docs/research/registry/model-feedback-codex-substrate-continuation-2026-11-30.md#research-scope-application-and-checkpoint-drift--2026-11-30). The policy is currently procedural; no automatic scheduling, isolation, resource enforcement or telemetry suppression is claimed.


## Research relevance and abstraction boundaries

A governing source constrains the questions pursued, not just the claims made or the operations permitted. The effective research assignment identifies the parent objective, current open decision or learning question, and applicable trust/scope boundary in the smallest useful form. Before materially descending another abstraction layer, investigating how a trusted premise is realized, or making a locally unresolved issue the next research obligation, identify the open parent decision that work could change. If none, record the assumption or claim limit and stop that branch. A newly discovered question is valid when its relevance to the parent objective is credible; the procedure does not demand a predetermined result, fixed task graph, per-deduction justification, or a separate decision record for every thought.

Distinguish a limit on a particular claim or realization from a practical blocker to an in-scope branch, a fundamental assumption requiring strategy disposition, and a blocker to all useful authorized work. A premise already accepted at the trust boundary is not an outstanding obligation to discharge. An out-of-scope uncertainty does not justify an evidence request or experiment. If a lower-layer observation changes the required abstract contract, removes a necessary trusted assumption, or distinguishes in-scope alternatives, retain that consequence at the appropriate abstraction and reassess. Otherwise continue independent relevant research.

At meaningful checkpoints, retain the next question and why it remains relevant when this is not obvious. A checkpoint's proposed next action is not new scope or authority. On resume, reapply the parent objective and current governing constraints; a generic continuation instruction is not permission to pursue stale or out-of-scope next actions. Strategy and coordinator apply the same relevance check before accepting evidence requests, experiment proposals, and blocker dispositions. Keep these checks proportional and use the existing assignment/resume records, not another startup form or mandatory reporting loop.

Kernel-0 example: assume correct operation of the available physical substrate within the explicit abstract trust contract. Analyze logical receipt ownership, causal closure and composition of trusted primitives; do not pursue electrical construction, loading, slew, transistor sizing or physical fixture qualification as ASES obligations. A missing abstract capability is a conceptual issue, not an instruction to construct hardware. The earlier NAND investigation supplies useful logical counterexamples without establishing a physical realization. This is a procedural candidate for P1/P2 based on actual field feedback; effectiveness in a subsequent session remains untested.
