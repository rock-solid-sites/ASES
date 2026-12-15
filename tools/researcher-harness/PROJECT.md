---
title: ASES Researcher Harness — Project Charter
version: 1.0.3
program: ASES
layer: Requirements
document_type: Requirements Specification
status: Active
authority: Canonical
canonical_repository: ases
depends_on:
  - docs/methodology/AI Orchestration Guide.md
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
  - docs/methodology/ASES Bounded Project Build Method.md
  - docs/methodology/Software Customization and Upstream Compatibility Method.md
related_documents:
  - docs/research/formal-computation-reuse-avoidance/FRONTIER-RESEARCH-INTERFACE.md
  - docs/research/formal-computation-reuse-avoidance/README.md
  - docs/research/registry/model-feedback-codex-substrate-reduction-2026-11-29.md
  - docs/research/Cross-Project Knowledge Index - Minimal Schema and Integration Boundaries.md
  - docs/research/experiment-register/ADMISSION-MECHANISM.md
  - docs/architecture/Execution Engine Vision.md
  - scripts/knowledge_index/README.md
consumed_by:
  - tools/researcher-harness/README.md
  - tools/researcher-harness/OPERATIONS.md
  - tools/researcher-harness/ENVIRONMENT.md
  - tools/researcher-harness/VERIFICATION.md
last_updated: 2026-12-15
---

# ASES Researcher Harness — Project Charter

**Identity:** Researcher Harness (RSRH). Individually owned ASES project, with public implementation and documentation in this directory of the ASES repository. Existing Projektor RSRH and Work Notes WNRSRH records are retained. Individual project status does not imply a separate Git repository, a replacement for the Execution Engine, or deployment.

**Lifecycle:** Tool subproject commissioned 2026-11-29, initial [experimental baseline](https://github.com/rock-solid-sites/ASES/tree/e90b426e01ab8cf523eed234c1279d79429875c4/tools/researcher-harness) published the same day. Operator promoted it to an individual ASES project 2026-11-30 (00:13 UTC). This date is the promotion decision, not an inferred first proposal. This charter is authoritative for project scope, ownership and direction only; proposed console mechanisms remain experimental until individually qualified and adopted.

## Objective and scope

Reduce frontier inference spent on routine research decisions' supporting operations, while preserving independent discovery, scientific meaning, evidence quality, reproducibility and continuity. The harness is an experimental realization of the [Research Console specialization](../../docs/methodology/AI%20Orchestration%20Guide.md#role-specific-consoles) of the general Console concept. It combines a coordinator-side preparation view and a researcher-side operational console without making model, agent, role, work or execution identity interchangeable. The interface should make proper evidence delivery, instrument usage, and reporting easier than unsupported actions; initially through convenience, observability and validation rather than mandatory mechanical enforcement. No graphical interface, persistent service or new database is required by the charter.

Coordinator prepares the active question, selected current skills and applicable pinned evidence, counterexamples and limitations, qualified capabilities, authority/resource envelope, verification and durable checkpoint. The task-specific checklist derives from governing skills and the existing task-scoped method; it is not a competing policy or universal document-loading requirement. Keep preparation readiness distinct from permission to execute. The researcher receives the smallest adequate source-linked initial view, with the right to request additional historical evidence by substantive question rather than known identifier. Coordinator-led discovery and source-verified bounded supplemental evidence through the existing handoff route are the default; narrowly scoped qualified direct reads remain available where appropriate. The initial packet is not a restriction on scientific inquiry. See [demand-driven retrieval](OPERATIONS.md#demand-driven-evidence-retrieval). Controller-only settings remain separate: select allowance-driven, duration-driven or bounded-work execution per task, with external monitoring and recovery; do not make researchers or builders audit their model identity, entitlement, usage or unrelated resource limits.

Passive checkpoint ownership is external by default: the coordinator observes and assesses available research outputs; the controller preserves source, execution and artifact custody through the existing verified recovery route. The researcher is not required to stop for periodic summaries or save receipts. Substantive requests and genuine completion remain researcher responsibilities; exceptional preservation at a natural scientific boundary is justified by material interruption-loss risk, not a reporting cadence.

Researcher capability priorities, informed by the original session's retrospective: scoped evidence retrieval; proof checking and counterexample search; verified checkpoint/recovery; experiment preparation distinct from execution; asynchronous handoff of stable independent obligations. Strategy and researcher share scientific judgment and implementation decisions; the researcher exercises local scientific judgment and escalates challenges to fundamental assumptions for strategy disposition. Orchestration coordinates execution rather than adjudicating conceptual blockers. Delegate only when the work is separable and the likely benefit justifies handoff/verification costs.

## Relationship and ownership crosswalk

| Neighbor / existing work | Relationship | Boundary |
| --- | --- | --- |
| [Formal Computation, Reuse and Avoidance](../../docs/research/formal-computation-reuse-avoidance/README.md) | Research antecedent and candidate techniques for eliminating/reusing computation; harness provides a practical evaluation context | ASES-25 owns broader formal research; harness neither subsumes nor activates it |
| [Frontier operational interface study](../../docs/research/formal-computation-reuse-avoidance/FRONTIER-RESEARCH-INTERFACE.md) | Source of the initial design, not competing implementation home | Keep original research evidence and design history in place |
| [Task-scoped information method](../../docs/methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md), current [skills](../../skills/current/README.md), bounded build method | Governing input to preparation, handoff, readiness and reporting | No copied or independently edited skill authority; consult current applicable sources |
| [Knowledge Index research](../../docs/research/Cross-Project%20Knowledge%20Index%20-%20Minimal%20Schema%20and%20Integration%20Boundaries.md), [prototype](../../scripts/knowledge_index/README.md), topic registry and archives | Candidate evidence providers and typed relationship/provenance model | No new knowledge store, search architecture adoption or archive migration; archive acquisition/maintenance and Unified Conversation Workspace retain separate ownership |
| [CodeGraph operational route](../../skills/current/codegraph-repository-research/SKILL.md) | Existing source-code structural instrument | Not a prose search engine; current owner maintains it |
| [Kernel-0 substrate study](../../docs/research/kernel-0/substrate-reduction/README.md), [original researcher feedback](../../docs/research/registry/model-feedback-codex-substrate-reduction-2026-11-29.md) | Concrete use case, replay fixtures and retrospective design evidence | Kernel semantics remain independently owned; physical construction and electrical qualification are outside ASES scope. The use case supplies conditional logical findings, not a hardware research obligation or a new kernel primitive |
| Lean, SMT, ASES-30 | Upstream instruments; future public Lean plugin investigation related but deferred | Reuse existing tools, do not duplicate prover or hosted service |
| [Experiment admission reference](../../docs/research/experiment-register/ADMISSION-MECHANISM.md), reviewer dispatch ASES-13, Resource Solver ASES-18/20, Work Notes controller | Existing decision/authority and execution integration boundaries | Harness is a consumer, not a second scheduler, authority service or ledger; preparation never grants execution authority |
| Projektor Development and Work Notes | Existing coordination, progress and checkpoint interfaces | Request targeted revision-safe updates through their owners; do not overwrite or fork existing tracking semantics |
| [Execution Engine Vision](../../docs/architecture/Execution%20Engine%20Vision.md) | Related methodology realization; harness may supply qualified evidence for later adoption | Not a kernel component, production control plane or proof of enforcement |
| VPS Bootstrap and authorized compute environments | Optional execution hosts | Replaceable, not durable stores; no host access, credentials or funding assumed |

These are directional explanations of existing dependencies or topical relationships; candidate technical integrations are not adopted architecture. No private archive text, account bindings or restricted graph data belong in the public project.

## Success and next work

Evaluate accepted findings and assurance scope per unit of exposed frontier effort, separately from model worker effort, compute time, wait/review/coordination overhead and unknown meters. Existing evidence is the 19 mock-wrapper assertions and a retrospective from the prior solo Sol run; neither establishes savings, actual current tool availability, proof equivalence or live controller integration. Prioritize scoped evidence retrieval and task-specific preflight, qualify the actual local tools, then checkpoint/recovery and stable handoff using existing owners. Details: [README](README.md), [operations](OPERATIONS.md), [environment](ENVIRONMENT.md), [verification](VERIFICATION.md). No new experiment, deployment, model run, funding or general enforcement authority is granted by project registration. The operator has clarified the parent-decision relevance rule and the physical trust boundary for the Kernel-0 use case; the [experimental operations procedure](OPERATIONS.md#research-relevance-and-abstraction-boundaries) records its current application. The [AI Orchestration Guide](../../docs/methodology/AI%20Orchestration%20Guide.md#agents-roles-models-and-consoles) owns the ASES-wide Agent/Role/Model/Console definitions and [strategic continuation policy](../../docs/methodology/AI%20Orchestration%20Guide.md#strategic-relevance-and-continuation); this charter specializes those concepts and does not prescribe a separate Console service. See the current verification record for the individually qualified slices, rather than treating the original baseline as the current capability inventory.
