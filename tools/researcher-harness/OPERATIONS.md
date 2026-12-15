---
title: Researcher Harness — Operation Card
version: 0.8.8
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
  - docs/methodology/AI Orchestration Guide.md
related_documents:
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
  - skills/current/README.md
last_updated: 2026-12-15
---

# Researcher operation card

This is a compact interface convention for the current local and manually supervised baseline. It is not a new startup requirement, model launcher, RPC protocol or authorization mechanism.

## Select the cheapest adequate operation

- Existing answer: inspect relevant source-pinned research, counterexamples and assumptions before recomputing. For prose use Git and the existing experimental [Knowledge Index](../../scripts/knowledge_index/README.md). For public source-code structure use the [current CodeGraph procedure](../../skills/current/codegraph-repository-research/SKILL.md) where actual authorized access and CI allowance permit. Never place restricted content in public issues.
- Local computation: use Lean tactics/checks, SMT, enumeration and existing deterministic fixtures. Use `harness.sh` for standalone tool receipts or the existing native project command for more complex imports.
- Independent proof/formalization or fixture preparation: send a bounded request to the already authorized controller. Do not select or launch a different model, access credentials or build a dispatch service. Preparation is not empirical execution.
- Unresolved scientific issue: retain it for frontier reasoning. Do not spend expensive inference on routine worker repair, tool installation, polling or transport failure.

## Demand-driven evidence retrieval

**Bound initial exposure, not the researcher's ability to obtain relevant knowledge.** Luna/coordinator selects governing requirements, the strongest applicable prior results with their assumptions and limits, relevant falsifiers and a few useful source/topic pointers. Give exact theorem statements and definitions when a deduction depends on them; a compact packet is not a reason to omit necessary premises. Avoid raw historical archives, experimental counts without their contracts, unnecessary tool catalogs and unrelated results. A prior report is not automatically a verified finding or governing requirement.

The researcher may ask for older work by conceptual question, missing proposition, definition, counterexample or claimed relationship, without knowing a path or revision. A short ordinary message such as “Evidence request: what is the strongest prior composition result, and what loss and observation assumptions does it require?” is sufficient. Add the decision it would change if not obvious. Do not require a new schema, issue, periodic report, or proof of necessity just to ask. Exact source retrieval may use an already qualified, narrowly scoped direct read when useful; do not expose broad discovery and archive tooling merely for this purpose.

The coordinator handles discovery through existing authorized Knowledge Index, Projektor topic/relationship navigation, Git/repository history, Work Notes and retained research archives/session records. Search pointers are not evidence. Resolve relevant candidates to original sources, inspect qualifications, counterexamples, supersession and applicability, preserve confidentiality, and use the existing console excerpt bounds and review rules. Prefer the exact claim, quantified premises, definitions, relevant separating history and failure/observation limits over summaries or experimental counts. No artificial requirement to find an exact result when it was not retained.

Return a bounded evidence response: answered / partial / not located / conflicting; compact answer and exact relevant original excerpts with repository, revision, path, line range and blob/digest or equivalent verified provenance; applicability and assurance limits; exact missing evidence, if any. Retain the request, sources and response externally with the owning assignment. Deliver only the relevant increment, not the accumulated archive. If a source is too large for an ordinary excerpt, preserve semantic completeness with separately scoped increments or an explicitly justified larger source view; do not truncate away assumptions to satisfy a byte budget.

Use the existing controller/worker handoff channel: a textual request in an emitted message or at a natural turn boundary is valid, and the controller can supply the verified response on the same-session continuation. Where a qualified live messaging/tool route exists, use it without unnecessarily interrupting the derivation; otherwise collect and deliver at the next available safe boundary. Continue independent valid reasoning while a request is outstanding; do not repeatedly poll, require a checkpoint, or assume every turn is the end of the campaign. If the evidence is indispensable, communicate the blocker rather than invent a premise. This is not an authorization to steer or interrupt an active native turn through an unqualified interface.

The December 15 Astra feedback specifically asked for the strongest existing sufficiency proposition, actual commitment/interruption-cut definitions, and failure/continuation obligations. The older archive itself remained missing; bounded related source excerpts were actually retrieved and preserved separately with their limits. This supports coordinator-side preparation and delivery at a qualified continuation boundary, not an automated live request/response channel or verified recovery of the missing archive.

## Bounded public replay

For an already qualified public deterministic operation, use [the instrument request route](INSTRUMENTS.md) from the authorized GitHub connector. Prefer retrieving existing evidence where sufficient; replay only when it adds assurance. Three exact operations are currently available. Preserve the issue/run identity and verify the actual receipt before using the result. This does not authorize arbitrary code execution, a new experiment or model dispatch.

## Checkpoint and recovery

**Default: coordinator/controller-owned passive custody, not researcher-owned periodic checkpoints.** The coordinator observes available emitted research outputs, artifact changes and substantive requests without injecting routine summaries, asking for progress reports or stopping an active derivation. The controller preserves the exact assignment and amendments, governing source pins, session/turn position, emitted outputs and authorized artifacts, open support requests, and the latest established or provisional claims with assumptions and unresolved obligations. Record partial, incomplete, provisional and established material distinctly; scientific completion and remote custody are independent. Use the existing [P3 controller checkpoint](RECOVERY.md#general-research-checkpoint--p3-candidate-contract) for authorized verified publication, and retain exact partial state if publication fails. Do not presume that an active session's unexpressed reasoning is observable or recoverable.

The researcher communicates at genuine completion, a substantive blocker, a necessary source or experiment request, a material contradiction or decision requiring Strategy, or an intrinsically useful scientific transition. No routine checkpoint response is required merely because time elapsed, a branch completed or a coordinator checked progress. Where material interruption-loss risk cannot otherwise be mitigated, the coordinator may request a compact preservation point at a natural mathematical boundary. This is an exception, not a cadence; do not make the worker await a receipt before continuing independent useful research. The earlier [worker-initiated save route](RECOVERY.md#save-and-continue-from-codex-cloud) remains available when necessary and qualified, not the default. For known public instruments use [read-only recovery](RECOVERY.md#recover-without-redispatch).

Evidence: the 15 December 2026 source-only Astra research campaign and same-thread retrospective/follow-up support passive custody qualitatively. Emitted native CLI results were preserved externally with verified Git readback; uninterrupted unpublished reasoning, automatic live publication, scientific correctness and causal allowance savings are not thereby qualified.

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

Strategy and researchers/builders share scientific judgment and implementation decisions. Strategy owns conceptual blocker disposition and research direction; orchestration owns dispatch, resource coordination, monitoring, external stopping and recovery. Researchers/builders own practical blocker resolution and escalation of fundamental issues. For each launch the caller chooses allowance-driven, duration-driven or bounded-work execution (with applicable authority and external resource limits). All modes permit early genuine completion of the parent objective or required escalation. For duration- or allowance-driven research, an intermediate result or completed turn is not completion of the campaign: continue relevant successor reasoning within the authorized scope and remaining envelope. The controller observes terminal state, reconciles the exact session and resumes only when appropriate; it does not manufacture work merely to spend an allowance. An external exhaustion/interruption is not a scientific result or completion; preserve the last verified checkpoint and resume under fresh authorization. Do not require a worker to predict an external stop or generate a closing response before it.

The prepared assignment identifies the current decision and a small set of promising independent or dependent successor obligations, including relevant source pins, assumptions and open evidence. They are starting points, not a compulsory task graph or limit on discovery. On practical friction, repair or use an authorized alternate route if useful. If a missing prerequisite affects one obligation, retain the exact missing premise and request the needed evidence/check through the existing Work Notes record, then continue independent valid work. If a credible finding calls a fundamental premise, objective or applicable authority into question, halt affected research and ask strategy for clarification; do not silently substitute a premise. When no useful authorized path remains, report the substantive blocker or genuine completion. Do not treat an unadmitted experiment as permission to execute it.

**Field case:** WNRSRH-3 uses one issue pointer, a compact source-pinned continuation from PR144/143, and successor obligations for phase receipts, occurrence identity, witness retirement and protected read-port composition. Physical comparator qualification was initially described as a parked implementation prerequisite; operator subsequently clarified that electrical qualification is outside ASES, not a pending research obligation. The worker used the handoff and pursued successor deductions, but drifted into physical questions before escalation. See the [retrospective](../../docs/research/registry/model-feedback-codex-substrate-continuation-2026-11-30.md#research-scope-application-and-checkpoint-drift--2026-11-30). The policy is currently procedural; no automatic scheduling, isolation, resource enforcement or telemetry suppression is claimed.


## Research relevance and abstraction boundaries

Apply the [canonical strategic relevance and continuation policy](../../docs/methodology/AI%20Orchestration%20Guide.md#strategic-relevance-and-continuation) and [task-scoped research continuation guidance](../../docs/methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md#research-continuation-and-relevance). The Research Console specializes the [general Console concept](../../docs/methodology/AI%20Orchestration%20Guide.md#console); it is not itself an agent, strategy authority, resource manager or proof of enforcement.

Kernel-0 example: assume correct operation of the available physical substrate within the explicit abstract trust contract. Analyze logical receipt ownership, causal closure and composition of trusted primitives; do not pursue electrical construction, loading, slew, transistor sizing or physical fixture qualification as ASES obligations. A missing abstract capability is a conceptual issue, not an instruction to construct hardware. The earlier NAND investigation supplies useful logical counterexamples without establishing a physical realization. When a bounded pair-holder question concludes, return to the parent substrate objective and select relevant independent questions. Do not investigate settled electrical details to extend execution.

The [field feedback](../../docs/research/registry/model-feedback-codex-substrate-continuation-2026-11-30.md) shows the corrected trust boundary was applied in a later continuation, while repeated local stopping still required operator intervention. Sustained autonomous continuation, cost savings and mechanical enforcement remain unqualified. The Console's procedures and supporting mechanisms are still individually experimental.
