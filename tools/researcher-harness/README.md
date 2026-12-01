---
title: ASES Researcher Harness — Navigation
version: 0.8.5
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
  - tools/researcher-harness/CONSOLE.md
  - tools/researcher-harness/TOPICS.md
  - tools/researcher-harness/REVIEW.md
  - tools/researcher-harness/OPERATIONS.md
  - tools/researcher-harness/INSTRUMENTS.md
  - tools/researcher-harness/RECOVERY.md
  - tools/researcher-harness/DECISION.md
  - tools/researcher-harness/READINESS.md
  - tools/researcher-harness/ENVIRONMENT.md
  - tools/researcher-harness/VERIFICATION.md
last_updated: 2026-12-01
---

# Researcher Harness

**Status:** experimental v0.8.5 (documentation and methodology reconciliation; P3 code unchanged), reviewed preparation console, candidate-specific decision extension, topic/relationship discovery, bounded public instrument requests and checkpoint recovery; not an unattended execution controller or a security boundary.

An individual ASES project implementing an experimental Research Console, a role-specific specialization of the [general Console concept](../../docs/methodology/AI%20Orchestration%20Guide.md#console), connecting existing research, deterministic computation and bounded delegation. Reduce scarce frontier inference spent on setup, formalization, verification, harness construction and orchestration, while retaining scientific ownership with the researcher.

The [operational interface research](../../docs/research/formal-computation-reuse-avoidance/FRONTIER-RESEARCH-INTERFACE.md) describes the design and unresolved questions. The implementation home is this subfolder, not a duplicate research repository. ASES-30 (future public Lean plugin) remains separate; reuse upstream Lean, solvers, proof tools, existing dispatch and knowledge sources.

**Project scope and relationships:** [Project Charter](PROJECT.md). Promotion on 2026-11-30 retains the existing implementation location and independent project identity.

## Start here

In an authorized Linux/GNU environment with Bash and coreutils, from the ASES checkout:

```sh
bash tools/researcher-harness/harness.sh inventory
bash tools/researcher-harness/test.sh
```

The inventory probes versions on PATH; a present binary or successful version probe is not qualification. Use preinstalled tools and an offline/no-secret execution workspace. Elan shims may attempt installation if the selected toolchain is absent: use a verified installed toolchain path, not an unqualified shim.

For a **trusted, standalone** Lean 4.19.0 source (Std imports available):

```sh
bash tools/researcher-harness/harness.sh run lean \
  docs/research/kernel-0/substrate-reduction/proofs/BoundedState.lean \
  /tmp/researcher-lean-check-01 60
```

For a trusted SMT-LIB input:

```sh
bash tools/researcher-harness/harness.sh run z3 \
  tools/researcher-harness/fixtures/contradiction.smt2 /tmp/researcher-z3-01 30
bash tools/researcher-harness/harness.sh run cvc5 \
  tools/researcher-harness/fixtures/contradiction.smt2 /tmp/researcher-cvc5-01 30
```

The output directory must be new and its parent must exist. The wrapper snapshots the input, records version, stdout, stderr, hashes, timestamps and exit status; limits the command wall time (1–600s, then a 2s kill grace) and output file size. It never installs tools, starts model inference, calls a provider, modifies source, publishes output or automatically reruns. Missing prerequisites return failure; no success receipt is invented. Exit zero means **process-ok**, not a proved claim or even successful semantic parsing. Check exact declarations, dependencies, allowed axioms and intended statement; independently validate SAT witnesses, bounds, solver unknown and diagnostics. Do not use this tool to execute untrusted Lean or SMT code in a credential-bearing environment. Timeout and file limits are not memory, network, filesystem or process-tree confinement.

The current wrapper is deliberately limited to a copied standalone input; project-local imports and exact dependency environments require their native project commands and a separate check. It does not claim statement comparison, proof isolation, kernel rechecking, or solver proof certification. Receipts hash the copied input and logs, not every dependency or binary. Promote retained sanitized results to their existing owner repository only after qualification; keep private data in approved stores.

## Next-decision preparation

[Decision-specific preparation](DECISION.md) extends the reviewed context with selected candidate mechanisms, primary-source receipts, exact prior research excerpts, counterexamples and the next unresolved comparison. The first actual NAND decision packet is under `trials/substrate-continuation-02/`. Its lightweight Node/Git checker does not rebuild the Go console or invoke instruments; it reports source identity, required tool identity and optional metadata collection shape, not research authority. The provisional PR143 remains explicitly unmerged. Receiving-session readiness is separate. This historical packet retains its original concrete comparison for reproducibility; do not reuse its physical qualification agenda as current Kernel-0 scope. See [current research disposition](../../docs/research/kernel-0/substrate-reduction/README.md#current-scope-and-continuation).

## Machine-generated readiness receipts

[Readiness receipt capture and reuse](READINESS.md) preserves the actual local decision-checker outcome and source/workspace/executable identities. A second role can check unchanged identities against an independently retained receipt digest without repeating the checker. Keep raw operational evidence at the authorized private destination and confirm connector access and authority separately. The historical v0.8 trial remains pinned for reproducibility. A new or resumed assignment must use the current authorized scope and recheck affected readiness identities.

## Local context and preparation console

[Build and use the local console](CONSOLE.md) to assemble exact Git-revision excerpts and check coordinator-selected skills and preparation fields. The [clockless context example](fixtures/clockless-context.json) uses pinned research and a frozen skill baseline; real-source partial checkout replay and the complete selected topic-to-preflight path passed, original full ASES-clone replay remains open. The console now connects the existing experimental Knowledge Index query interface to pinned Git excerpts, rejects mismatched indexed content, and produces candidate ranges for coordinator review. This is lexical discovery and read-only preparation, not semantic evidence acceptance, readiness authority or execution. [Topic and relationship navigation](TOPICS.md) now adds existing Projektor topic, backlink and issue-link records, related-work notices, and one-hop public Knowledge Index relationship discovery. No new graph or authority store. Live connector snapshots, fresh actual upstream index construction and the full selected graph-to-preflight path are qualified within the documented local replay scope. Prefer real research data and actual versions/routes for nondestructive tests; retain isolated synthetic cases for deliberate controls only.

## Evidence review

[Evidence applicability and supersession review](REVIEW.md) connects actual preflight, documentation metadata, selected graph and topic records, comparison-revision checks and explicit coordinator judgments into a reviewed context. Real-data replay passed; review is not scientific acceptance, independent assurance or execution permission.

## Deterministic instrument requests

[Bounded public instrument requests](INSTRUMENTS.md) provides a connector-assisted Actions route for three exact qualified operations. Actual Chat dispatch and independent result verification passed; no local installation, secrets, inference or new service. It is not a general controller or arbitrary proof executor.

## Checkpoint and recovery

[Checkpoint and recovery](RECOVERY.md) uses existing Git evidence and Work Notes resume records. The read-only public instrument recovery adapter recovered an actual completed request with lost local handles and unavailable live log, without another instrument execution. The [P3 serialized checkpoint operation](RECOVERY.md#p3-implemented-slice--v083) qualifies a bounded controller-side Git publication and Work Notes readback/recovery route for an already-materialized commit. Not a cross-system transaction; receiving-session integration remains open.

## Session preparation and handoff

- [Environment and qualification](ENVIRONMENT.md): installation prerequisites, known controls, what is not tested.
- [Researcher operation card](OPERATIONS.md): compact instructions, existing evidence retrieval and manual worker requests/results.
- [Verification record](VERIFICATION.md): actual tested baseline and remaining blockers.

Do not expose unqualified tools as available or have frontier agents spend inference repairing infrastructure. No new service or general queue in v0.1. Use direct deterministic tools first. Use an authorized existing controller for cheaper model work, with immutable request, restricted scope and independently qualified result. A request is not launch authority. Full automatic dispatch belongs to the existing controller work and is not implemented here.

## Proposed console preparation and execution contract

Operator direction, 2026-11-29: the console is both the coordinator's handoff preparation interface and the researcher's operational interface. Make sound evidence delivery, tool use, verification and reporting the convenient path even before mechanical enforcement exists. This is proposed behavior, not implemented functionality.

Derive a task-specific preflight from the [current skills index](../../skills/current/README.md) and [canonical task-scoped method](../../docs/methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md). The coordinator resolves the active question, expected outcome, applicable sources and skill versions, read/apply versus reference decisions, exact source revisions and access, established findings and counterexamples, open assumptions, qualified tools, evidence obligations, approved authority/envelope and durable destination/resume position. Record relevant missing, conflicting, stale or unqualified items explicitly. A source being linked or marked read is not proof of correct application; distinguish mechanical availability/identity checks from model-assessed relevance and adequacy. Do not load all saved skills or impose a universal startup packet. The preflight is a projection of existing task requirements, not another authority source. At material abstraction changes and resume points apply the [research relevance procedure](OPERATIONS.md#research-relevance-and-abstraction-boundaries): parent objective, governing trust boundary, next relevant question; a source pin does not establish correct application.

Preload only the effective task view for the intended role, with concise source excerpts and complete sources available on demand; keep independent reviewers free from originating verdicts where required. Separate preparation-ready from execution-authorized. At handoff, surface unresolved prerequisites rather than pretending readiness; requalify material changes to sources, tools, scope or authority. Record actual capability qualification in the intended environment, not an inventory assertion alone.

During execution, the console should offer scoped evidence retrieval, deterministic checks and concise receipts, checkpoint/recovery, preparation distinct from experiment admission/execution, then optional asynchronous stable-obligation handoff. A result should expose claim, evidence/revision, assumptions, limits, failure or unknown, and next decision where material. Use existing repository, Work Notes and Projektor ownership rather than a parallel source of truth; do not turn this into a mandatory reporting ceremony for trivial operations. Derive completion evidence from actual tool receipts and readback where available. Track direct/bypassed or unobserved actions as such, never claim coverage from tool availability.

Initially these are affordances and procedural checks, not authorization, isolation or enforcement. Do not claim that an agent cannot bypass the console or that it has verified a scientific abstraction merely by checking a proof. Later mechanical enforcement is separate existing controller/ASES work. See the [original researcher's retrospective and console priorities](../../docs/research/registry/model-feedback-codex-substrate-reduction-2026-11-29.md). No graphical UI, new storage, tool implementation or experiment is selected by this direction.

## Next bounded work

The initial evidence review and complete selected reviewed-context path passed. Qualify actual current-source handoff and refine semantic passage selection as needed; the bounded Lean/SMT qualification and actual Chat connector request/result round trip passed. The initial durable instrument checkpoint and interrupted collection replay passed. Next qualify actual frontier caller access to the checkpoint operation, broader publication paths only where needed, and statement-preserving candidate-proof checking before any authorized proof-worker task. Reuse existing experiment admission and provider controls. Keep public plugin investigation and larger multi-host scheduling deferred. P1/P2 relevance refinement awaits a subsequent field check; P3 remains controller-qualified, not yet integrated into the receiving session; P4 candidate-specific statement-preserving formalization, P5 actual receiving-host receipt reuse and P6 targeted logical evidence/delegation remain distinct work. The [ASES methodology](../../docs/methodology/AI%20Orchestration%20Guide.md#agents-roles-models-and-consoles) governs Agent, Role, Model and Console and strategic relevance; this implementation guide supplies evidence and operating details, not independent definitions or adoption of every mechanism.

License: repository [LICENSE](../../LICENSE).
