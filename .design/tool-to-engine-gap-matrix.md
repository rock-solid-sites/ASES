---
title: Tool-to-Engine Gap Matrix (Track C — Advisory)
program: EDASES
layer: Research
document_type: Advisory
status: Draft
authority: Derived
canonical_repository: edases
parent_issue: "#506"
classification: Track C advisory — no engine build recommendation (parallel API-candidate branch owns that)
related_documents:
  - docs/architecture/Execution Engine Vision.md
  - to-file/Proposal: EDASES Execution Engine.md
  - docs/research/registry/Hookability-Matrix.md
  - docs/research/agent-tooling-and-permission-enforcement-reviewed.md
  - .crosslink/knowledge/agent-orchestration-playbook.md
  - docs/research/Workflow Topology Design and Reasoning Record.md
depends_on:
  - Concept: Levels of Abstraction
  - AI Orchestration Guide
labels: [gap-matrix, advisory, execution-engine]
last_updated: 2026-08-29
---

# Tool-to-Engine Gap Matrix — Track C Advisory

**Historical advisory, not a build recommendation.** This matrix documented the semantic distance between the tooling inspected in August 2026 and the proposed EDASES execution-engine responsibilities. The parallel API-candidate/engine-design track owned the build-versus-buy decision; this document supplied evidence for that decision, not a verdict. (Evidence: lines 25–28, 301–317.)

## 0. How to read this document

The matrix compared eight engine guarantees with four tooling surfaces using five labels: **satisfies**, **partially**, **requires adaptation**, **semantically incompatible**, and **unnecessary**. A feature with a similar name did not count as satisfying a guarantee if its semantics differed. The evidence base included Crosslink, OpenCode and its guards, a Claude wrapper, and liveness/watchdog scripts. Claims were framed with certainty labels and explicit statements of what had not been tested. (Evidence: lines 31–38, 57–65, 94–104.)

## 1. Context

### 1.1 What this matrix is testing

The comparison adapted the semantic-matrix method in the EDASES Execution Engine Proposal and priorities in the Hookability Matrix. Its eight rows represented vision-level responsibilities: state gates; durable execution identity; worker ownership and leases; durable timers; execution history and replay; observability; knowledge/context management; and mechanical enforcement. The four columns represented Crosslink, OpenCode plus current guards, the Claude wrapper, and watchers. (Evidence: lines 42–46, 70–92.)

### 1.2 Inputs (canonical)

The named inputs were the Execution Engine Vision, the EDASES Execution Engine Proposal, the Hookability Matrix, and a reviewed assessment of agent tooling and permission enforcement. The Vision supplied the responsibility names; the Proposal supplied the classification method and acceptance criteria; the Hookability Matrix supplied ranked enforcement priorities; and the tooling review calibrated what deployed guards actually enforced. The source described the Vision as canonical in an `ases-engine` mirror. (Evidence: lines 48–55.)

### 1.3 Evidence base inspected this session

The assessment reported inspecting deployed binaries/configuration and source for each surface, with versions and provenance recorded for the August 29, 2026 session. It also noted worktree/branch context and that the watcher system was observational: the kickoff timer ran at 15-second cadence, the watchdog at 120 seconds, and the liveness checker used pane-hash and process-tree signals. These are historical inspection details, not current version claims. (Evidence: lines 57–65.)

## 2. Method

### 2.1 Row definitions (8 engine-vision primitives)

The rows expressed guarantees rather than feature names. In brief: state determines allowed actions and evidence-gated transitions; execution identity survives worker replacement; ownership is exclusive, leased, and queryable; scheduled actions survive restart and fire once; typed history reconstructs state; observability distinguishes process activity from meaningful progress; task-scoped context and reasoning relations persist; and invariants are enforced without relying on agent cooperation. (Evidence: lines 70–83.)

### 2.2 Column definitions (4 tooling surfaces)

Crosslink held issue/work state and coordination metadata while delegating execution. OpenCode and its guards formed the tool-call policy boundary. The Claude wrapper handled dispatch-time model discipline and resource limits, not workflow state. Watchers observed and notified but, in their reported Phase 1, did not kill or relaunch workers. (Evidence: lines 85–92.)

### 2.3 Five-way classification (§11)

**Satisfies** meant the guarantee matched without reinterpretation; **partially** meant a meaningful subset existed; **requires adaptation** meant the concept was compatible but needed material rework; **semantically incompatible** meant the apparent feature encoded the wrong invariant or could not model the guarantee; and **unnecessary** marked a legitimate non-goal for that surface. (Evidence: lines 94–104.)

## 3. The 8×4 Matrix

The matrix’s principal findings were:

- **State gates:** Crosslink and OpenCode were partial: they gated selected commits or tools, not general domain transitions. The wrapper and watchers were semantically incompatible with state gating.
- **Durable execution identity:** Crosslink was partial because issue/work state persisted, but no execution entity distinct from issue and session supported worker attachment after recovery. OpenCode session identity and watcher tmux-session identity did not survive as execution identity; the wrapper did not need this role.
- **Ownership and leases:** Crosslink and OpenCode were partial, with ownership/role controls but no complete lease and expiry model. Watcher signals could be adapted into lease monitoring; the wrapper only propagated agent type.
- **Durable timers:** Crosslink required adaptation; OpenCode and the wrapper’s process timeout were semantically incompatible with scheduled transitions. Watchers were partial: they detected staleness, but scheduling/debounce state was not durable engine state.
- **History and replay:** Crosslink, OpenCode, and watchers were partial. Their comments, git history, session events, or local JSONL did not provide a typed, atomic execution event log with deterministic replay. The wrapper did not need this role.
- **Observability:** Watchers satisfied the detective-observability criterion, especially the v2 distinction between meaningful file progress and process/session activity. Crosslink, OpenCode, and the wrapper were partial; their signals did not constitute authoritative execution progress state.
- **Knowledge/context:** Crosslink was partial because knowledge and reasoning were stored in documents and conventions rather than queryable relationship entities. OpenCode conversation history was semantically incompatible with a persistent knowledge model; wrapper and watcher knowledge roles were unnecessary.
- **Mechanical enforcement:** Crosslink, OpenCode, and the wrapper were partial. They enforced selected git, tool-role, or model rules, but not general state invariants. Watchers were incompatible because Phase 1 only monitored and notified.

The matrix therefore distinguished real, narrow controls from the broader engine guarantees they did not establish. (Evidence: lines 106–123, 127–172.)

## 4. Per-row elaboration (why the cell is that value)

The elaboration emphasized the semantic limits behind classifications. A commit gate was not a general transition machine; durable issues and git branches did not equal a stable execution to which a replacement worker could attach; queryable locks were not heartbeat-backed leases; polling or process timeouts were not durable exactly-once scheduled transitions; prose comments and commits were not replayable typed events; and markdown knowledge pages did not expose reasoning edges as queryable entities. Watchers’ progress signals were the strongest observability evidence, but remained detective rather than enforcement mechanisms. (Evidence: lines 127–172.)

### R1 — State gates

Crosslink gated a narrow git operation and OpenCode guards acted on tool identity or role, not execution state. The wrapper checked model arguments; watchers observed sentinel values. None provided a general state-to-permitted-action/evidence machine. (Evidence: lines 129–132.)

### R2 — Durable execution identity

Crosslink preserved work across restarts but recovery created a new session/worktree rather than attaching a worker to a stable execution. OpenCode and watcher identity were session-bound. (Evidence: lines 134–138.)

### R3 — Worker ownership / leases

Ownership was inspectable in Crosslink, but locks had no TTL or heartbeat expiry. OpenCode enforced role-based tool access rather than work leases. Watchers already measured signals useful to a lease monitor, but only reported them. (Evidence: lines 140–144.)

### R4 — Durable timers

Polling cadences and stale-heartbeat detection were not durable scheduled transitions. Watcher debounce/threshold state could be lost with watcher failure, and external process timeouts killed processes rather than scheduling a state change. (Evidence: lines 146–150.)

### R5 — History / replay

Issue comments and git history were durable but not typed, transactional execution events from which current state could be deterministically reconstructed. OpenCode session events and watcher logs had scope or durability limitations. (Evidence: lines 152–155.)

### R6 — Observability

The liveness checker’s v2 design combined bounded file-progress inspection, process-tree aliveness, pane-hash freeze detection, and a multi-signal verdict. The source reported that it addressed two v1 failure modes: misleading git reflog activity and trusting sentinels without checking process aliveness. This was the strongest observed engine-adjacent primitive, but did not enforce transitions. (Evidence: lines 157–160.)

### R7 — Knowledge model / context

Crosslink documents preserved knowledge in prose, but not as first-class queryable relations such as observation-supports-finding. OpenCode history was a context blob rather than task-scoped recoverable knowledge. (Evidence: lines 162–166.)

### R8 — Mechanical enforcement

Guards and wrapper checks enforced selected rules. The source also documented limits: prefix-based checks, relaxed tracking, indirect command paths, and S1/S2 plugin-loading divergence. Thus these controls did not establish general state-transition enforcement. (Evidence: lines 168–172.)

## 5. Scoring against Proposal §14 Acceptance Criteria

The aggregate score was **5 MET, 11 PARTIALLY, and 8 NOT MET** across 24 criteria, counted from the document’s per-criterion judgments. Strongest results were distinguishing activity from meaningful progress and preserving operator intervention; other reported MET items were attention without mandatory termination, reuse of existing infrastructure, and avoiding unnecessary general-workflow scope. The score was not independently re-adjudicated in this summary, and the source noted that the criteria were unweighted. (Evidence: lines 174–207, 284–288.)

The major unmet areas were general state integrity, worker replacement/attachment, durable timers, and deterministic replay. Several criteria were partial because issue/work state and monitoring survived or remained queryable, but execution-specific identity, leases, timers, or authoritative state did not. (Evidence: lines 176–205.)

## 6. Scoring against Hookability Matrix §14 Priorities (re-ranked top-13)

The source mapped thirteen previously ranked hookability priorities to the engine rows. The top three were quota-parking detection, a three-state fetch guard, and live model-catalog verification. They addressed observed operational failure classes, but were not themselves state-gating or durable-execution primitives. Among lower-ranked priorities, pre-flight checks were the clearest route toward real state gates, while checks for temporary artifacts and traceability could improve history. The advisory cautioned against prioritizing elegant engine abstractions ahead of high-ranked observed failures. (Evidence: lines 209–231.)

## 7. Synthesis — what current tooling already gives vs. the engine gap

### 7.1 Strengths to reuse (evidence-based, proven)

The source identified four reuse strengths: durable work preservation through Crosslink and git; detective process-versus-progress observability; real but scoped enforcement in guards and the model wrapper; and an established policy of attention without automatic termination. These supported integration and targeted extension, not a conclusion that an engine was or was not warranted. (Evidence: lines 235–240.)

### 7.2 Gaps that are engine-defining (cannot be closed by hook tightening alone)

Six gaps were identified as requiring more than tighter hooks: general state gating; execution identity distinct from work item; heartbeat-backed lease/TTL ownership; durable scheduled transitions; typed event history with deterministic replay; and a queryable knowledge graph. The source treated these as falsifiers for the bespoke-engine hypothesis: if existing components could provide them simply, reuse would be favored; if not, a focused engine hypothesis would gain support. This was a research framing, not a build decision. (Evidence: lines 242–253.)

### 7.3 Misleading similarities (semantically incompatible cells)

Three similarities were explicitly rejected: process `timeout` is not a durable scheduled transition; a Crosslink session is not a stable execution; and tool/role guards are not state-transition enforcement. Treating them as equivalent would obscure the guarantees still missing. (Evidence: lines 255–263.)

## 8. WHY / WHAT / HOW CERTAIN / WHAT-NOT-TESTED

The source disclosed reasoning, basis, certainty, and untested questions for material claims. Its strongest qualifications were that watcher-at-scale cost and false negatives were not measured; a durable timer-table prototype and alternative knowledge-store designs were not tested; and some cited bypasses were not re-run in this advisory session. The 5/11/8 count was mechanical, while each classification inherited the certainty of its supporting evidence. (Evidence: lines 265–299.)

### 8.1 Matrix cell claims

Evidence labels varied by claim: some findings were marked **proven** from inspected configuration, logs, or source; others were **evidence-based**, particularly where conclusions involved architectural interpretation or unmeasured scale behavior. Explicit non-tests included possible state-store designs, lease semantics, durable-timer prototypes, watcher scaling and false negatives, knowledge-store alternatives, S1 parity implementation, and a dispatch-time typo-model demonstration. (Evidence: lines 269–280.)

### 8.2 §14 scoring claims

The reported totals were a direct count, not a weighted score. The source characterized observability as the strongest MET because of its combined signals and documented v1 fixes, while noting that detective observability had not been proven equivalent to authoritative engine state. It also did not determine whether resolving the top three hookability priorities would alter build-versus-buy economics. (Evidence: lines 282–288.)

### 8.3 Cross-document calibration

The source reported reading the Vision, Proposal, Hookability Matrix, and reviewed tooling assessment on August 29, 2026. It noted the Proposal remained a draft for adversarial review, and that live re-verification of every bypass in the reviewed tooling document was outside this analytic advisory. (Evidence: lines 290–299.)

## 9. Advisory boundaries and handoff

### 9.1 What this advisory does NOT do

It made no build recommendation, compared no external workflow systems beyond current tooling, and proposed no architecture or final engine boundary. Those decisions belonged to the parallel API-candidate/engine-design work; external system comparison was identified as future research. (Evidence: lines 303–307.)

### 9.2 Handoff to the API-candidate / engine-design track

The receiving track was asked to verify evidence against binaries/source, re-score after tooling/schema changes, treat the 5/11/8 score as a lower bound because targeted checks could improve partial criteria without an engine, consider the highest-ranked observed failures, and use the explicitly untested items as inexpensive falsification experiments. (Evidence: lines 309–316.)

### 9.3 Maintenance

The original advisory called for re-scoring when Crosslink schema, guard behavior, wrapper checks, or watcher cadence/thresholds changed, and for revisiting mappings when the related proposal or Hookability Matrix changed. These were maintenance notes in the historical document, not present-day operational authority. (Evidence: lines 318–324.)

## 10. Evidence index (quick verification)

The original supplied verification pointers to the Crosslink version/configuration and guard sources, OpenCode version and plugins, wrapper, watcher thresholds/signals, runtime guard logs, and Hookability Matrix S1/S2 discussion. These pointers document the provenance of the assessment; their present availability or validity was not rechecked here. (Evidence: lines 326–342.)

## 11. Document history

The source recorded an initial Track C advisory dated August 29, 2026, associated with issue #506 and branch `feature/gap-matrix`. It said this replaced no prior deliverable. This history is retained only as provenance. (Evidence: lines 344–350.)
