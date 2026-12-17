---
title: System Feedback — shared design evidence
version: 2026-12-17.4
program: ASES
layer: Research
document_type: Registry
status: Active
authority: Derived
canonical_repository: ases
last_updated: 2026-12-17
---

# System Feedback

**Purpose:** make the experience of using ASES-related systems available across design, implementation and evaluation conversations. Both humans and models are users. Technical availability, correctness and usability are distinct.

Start here for relevant feedback; select only the records that can change the task at hand. Do not load the entire collection by default. The owner approved this collection and its integration into existing build/feedback practices on 17 December 2026. Individual suggestions are not adopted specifications or automatically authorized assignments.

| Record | Perspective | Systems / friction | Disposition |
| --- | --- | --- | --- |
| [IF-001 Console and launcher usability](model-feedback/console-launcher-usability-2026-12-17.md) | Model, GPT-6.2 chat | Console, launcher, Solver, Observer, Agent System; cognitive, discovery, interaction, recovery, epistemic | Design feedback; acceptance candidates; untested |
| [IF-002 Persistent execution degradation](operational-issues/persistent-execution-degradation-2026-12-17.md) | Operator and model retrospective | Coordination, console, launcher; cognitive, recovery, epistemic | Observed incident; mechanism unverified |
| [IF-003 Live design collaboration](operator-feedback/live-design-collaboration-2026-12-15.md) | Operator | UI design, preview, coordinator; interaction, discovery, epistemic | Observed non-delivery; candidate checks |
| [IF-004 Operator-mediated debugging](operator-feedback/operator-mediated-debugging-2026-12-01.md) | Operator | Tool access, debugging, coordinator; interaction, recovery | Existing failure evidence; candidate improvements |
| [IF-005 Compact source examination](successful-patterns/compact-source-examination-2026-12-15.md) | Operator-directed design, measured operation | Console, source representation; cognitive, discovery, interaction | Bounded positive evidence; model-efficiency benefit not yet measured |
| [IF-006 Operation-boundary continuity](model-feedback/operation-boundary-continuity-2026-12-17.md) | Model, GPT-6.2 implementing Chat | Console, provider adapters, Solver, Observer; interaction, recovery, epistemic, cognitive | Firsthand bounded observations; composed interface evaluation pending |

| [IF-007 Live free-model source-tool panel](model-feedback/live-source-tool-panel-2026-12-17.md) | Model users, exploratory trial | Source examination, Console, Solver; cognitive, interaction, recovery, epistemic | Real retained-source use; expansion feedback; composed interface untested |

| [IF-008 Source interaction candidate comparison](model-feedback/source-interaction-candidates-2026-12-17.md) | Bounded external experiment and two model families | Source examination; cognitive, interaction, epistemic | Adaptive promising; contiguous optional; trace replacement rejected; no production change |

| [IF-009 Item-level coordination](model-feedback/item-level-coordination-2026-12-17.md) | Model, GPT-6.2 coordinator | Falsework, Console, Solver, Observer, review and receipt lifecycle; cognitive, interaction, recovery, epistemic | Actual 31-document workload; positive pattern and observed friction; composed improvement untested |

| [IF-010 Policy at the point of action](model-feedback/policy-at-point-of-action-2026-12-17.md) | Operator direction and model coordinator | Console, access boundary, Solver, launcher, Agent System, Observer; cognitive, recovery, discovery, interaction, epistemic | Actual costly non-delivery; planned safeguards and untested evaluation candidates |

## Use in design and construction

1. Consult relevant records while determining requirements and interfaces; preserve original observations separately from interpretation. Add attributable counterexamples or additional perspectives without editing away disagreement.
2. Route justified design changes to the existing system owner, decision record and Work Notes. Record the disposition (considering, adopted for scoped build, deferred, rejected, implemented awaiting evaluation, evaluated). A feedback record grants no authority to dispatch, change permissions, spend or promote.
3. Use actual reference workloads and comparable conditions to test claimed improvements, including legitimate negative and recovery cases. Link exact build, acceptance tests and observed outcome back to the original record. Distinguish qualitative preference from measured efficiency, and successful fixtures from end-to-end results.

Collect meaningful feedback from ordinary successful work as well as failures; no new per-task ritual, reporting service or universal metrics gate. Paperclips multi-perspective retrospectives may supply independent accounts; keep originals separate from synthesis. The existing [task-scoped information method](../docs/methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md) governs intake and destination ownership; [bounded-build method](../docs/methodology/ASES%20Bounded%20Project%20Build%20Method.md) governs adopted requirements and acceptance.

## Boundaries

**Terminology:** System Feedback is evidence of system use, not Work Issues (actionable work assignments). Keep existing IF record identifiers stable; the collection was formerly called Issues and Feedback. Old paths are navigation-only pointers to these records.

- [Failure Matrix](../docs/research/registry/Failure-Matrix.md): cumulative failure evidence and causal limits.
- [Capability evidence template](../docs/research/registry/model-feedback-template.md) and [Capability Registry](../docs/research/registry/AI%20Capability%20Registry%20Specification.md): observations about model/route capabilities, not ratings of system UX.
- This collection: firsthand experience, observed friction/benefits, design preferences and candidate evaluation. Link existing evidence; do not copy entire incidents or create competing registries.
- Existing specifications, Projektor decisions and Work Notes remain authoritative for adopted requirements, execution and acceptance.

Use [the record template](TEMPLATE.md) when useful; short entries and linked original records are valid. Record stable IDs, date, source, relevant version/role, evidence quality, uncertainty and follow-through. Friction tags: discovery (finding capabilities), cognitive (unnecessary inference), interaction (calls/context shifts/manual work), recovery (resumption/alternatives), epistemic (knowing state/outcome). Positive tags may use the same vocabulary. More than one applies; tags are navigation, not diagnoses.

**Publication:** this repository is public. Retain raw private chat/source/telemetry only in authorized private destinations; publish sanitized observations or pointers where permissible. Never publish credentials, private repository contents, sensitive account data, or unapproved internal conversation exports. An unavailable source stays explicitly unavailable. This index is a curated navigation artifact, not a mandatory exhaustive catalog or a new infrastructure service.
