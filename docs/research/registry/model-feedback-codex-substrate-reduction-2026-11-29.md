---
title: Codex substrate reduction run retrospective
program: EDASES
layer: Research
document_type: Research Record
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/registry/AI Capability Registry Specification.md
related_documents:
  - docs/research/formal-computation-reuse-avoidance/FRONTIER-RESEARCH-INTERFACE.md
  - tools/researcher-harness/VERIFICATION.md
last_updated: 2026-11-29
---

# Codex substrate reduction run retrospective

This is a same-run assessment of a solo Codex research session in a managed workspace, with shell, Git, a Work Notes connector and local Lean 4.19.0 installed during the run. The served model build, effective effort, input/reasoning/output tokens, billing, context high-water mark and activity-level elapsed times were unavailable. The strongest reasoning and offload assessments below are retrospective judgments. No delegation was performed, so comparative cost, latency, quality and delegation overhead remain unmeasured. [Pinned run record](https://github.com/rock-solid-sites/ASES/tree/12d010eab53142550415a097fbe63cef17178ea4/docs/research/kernel-0/substrate-reduction)

## Where research judgment mattered

- **Choosing the actual observation contract.** The synchronous reference packages capture, currentness, whole publication and order. The reduction had to preserve attributed catalog decisions and nonvacuous positive traces while allowing temporary read unavailability and unresolved contention. In the first phase model I initially stored a candidate and reply without the proposal. Two offers producing identical outputs could then be relabelled during publication. I corrected the state and trace labels before publication. Lean can check a model with the wrong observation contract. Deciding what it must preserve remained research work. [Event model and exact labels](https://github.com/rock-solid-sites/ASES/blob/45c5541589d4c95d253c5248fb3af25ffd67952c/docs/research/kernel-0/substrate-reduction/proofs/EventDriven.lean)
- **Finding the counterexample that changes the design.** The external-zero check looked sufficient until an old X₀ internal branch and a new Y₀ could activate the wrong output. That counterexample changed the proof target from “acknowledge reset” to “prove what reached the effect path.” The next derivation isolated old-only branches that can actually enable a wrong term. The shortest-cycle argument for overlapping local orders and the two-install counterexample to one-hot reads also required choosing the right abstraction before proof search. [Selective reset](https://github.com/rock-solid-sites/ASES/blob/12d010eab53142550415a097fbe63cef17178ea4/docs/research/kernel-0/substrate-reduction/Selective-reset-evidence.md) · [Local orders](https://github.com/rock-solid-sites/ASES/blob/12d010eab53142550415a097fbe63cef17178ea4/docs/research/kernel-0/substrate-reduction/Ordering-overlapping-supports.md) · [State encoding](https://github.com/rock-solid-sites/ASES/blob/12d010eab53142550415a097fbe63cef17178ea4/docs/research/kernel-0/substrate-reduction/State-encoding-without-an-atomic-write.md)
- **Deciding what is genuinely retained.** The reply-only quotient depended on a future observation. A currently unavailable right can become available through an unused lane. Erasing content or work bits using only current rights would therefore collapse distinguishable histories. Once the probe suffixes and reachability cases were fixed, computing the counts and checking their arithmetic were deterministic. [Reply-only quotient](https://github.com/rock-solid-sites/ASES/blob/dfe767fc0e80f66e03cbff6998d72041f154a3c6/docs/research/kernel-0/substrate-reduction/Reply-only-information.md)

## Observed operating costs and failures

| Observation | Evidence and attribution |
| --- | --- |
| Wall clock and publication cadence | From the first recorded clock reading at 09:13:05 to public readback at 10:12:00 Budapest time, 58m55s. The pinned Git range contains 24 substrate commits. Committer timestamps span 55m13s with a 129s median gap. These are run and checkpoint times, with inference, tool waiting and authorship interleaved. |
| Deterministic verification | The final check passed 23 Lean files and 49 repository tests. The test runner reported 0.123s for its own test execution. The link audit checked 140 local or pinned links and remote verification compared 49 files byte-for-byte. Counts measure artifacts and checks rather than idea quality. |
| Retrieval and context | I first read the obsolete adapter in the stale checkout. The run then obtained an isolated checkout, the actual current adapter and four pinned revisions. An overbroad discovery dump and a batch of source reads reported roughly 19,000 and 15,700 pre-truncation output tokens. Tool truncation forced smaller follow-up reads. These figures are per-output metadata. They do not reveal effective model-visible context, total token use or a compaction cost. |
| Proof authoring | Several initial Lean failures were routine parser or proof-script errors. In the reply-only model, `bv_decide` treated record projections through a conditional as opaque and reported a potentially spurious counterexample. Expressing the same transition as Boolean field selections let the solver finish. Correct formulation needed review. Routine diagnostic interpretation and repair could have been offloaded after fixing the statement. |
| Host and publication | Lean was initially absent from PATH. I downloaded a pinned release while source work continued. The advertised release size was about 344 MB. The `gh` authentication probe failed while ordinary Git worked. One main update raced a concurrent commit and needed a fetch, rebase and retry. Another staging attempt encountered an index lock during concurrent Git operations. These are tooling and coordination observations. |
| Operational record | The tracker body already exceeded 15,000 characters. Updating a single active section required reading the complete body across cursors, rewriting it and verifying the whole body again. Several helpers took roughly 5–8 seconds each. The update interface exposed no expected-revision argument. A helper reduced repeated reasoning, but the network round trips and replace-all transaction remained. |

## What to remove, automate or offload

**Eliminate repeated reading and repeated prose.** A narrow source view keyed by immutable revision, section, applicability and supersession would keep complete artifacts on disk and load only the relevant claim, counterexample and limits. Generate link indexes, count tables and receipt fields from their source artifacts. Keep approval and experimental evidence gates intact. Use public readback as a separate check after a verified fast-forward.

**Automate the deterministic path.** Preflight the real workspace and pin/provision the actual Lean version before a research session. Return concise, durable per-target receipts for Lean, finite calculations, link audits and negative controls. Bundle stage/check/publish/readback into a serialized operation that stops on an actual conflict. Give Work Notes a revision-checked section mutation and concise readback. Separate tool timing and inference counters in telemetry. Those improvements would reduce model work without adding a handoff. The actual saving in minutes or allowance is unknown.

**Offload batches of frozen proof or evidence tasks only when they are independent.** Examples include proof-only tactic repair for `transferMaintainsSingleSelection`, arithmetic verification already expressible with `decide`, or pinned source extraction against a declared query. Prefer the deterministic checker by itself for arithmetic and verification. For a model worker, freeze the definitions, declaration types, permitted axioms and source revision. A proof worker may propose a premise change separately. An independent checker should verify the original statement and report exact evidence. Consistent formatting or a zero exit code cannot detect semantic weakening.

Delegation would have been inefficient while deciding what counts as an event, tightening the observer promise, or following a counterexample into the next proof. The context would change before a brief was settled, then have to be re-explained at review. Tiny scripts and local diagnostics also offer little opportunity to repay briefing, queueing, duplicated context, review and reintegration. Batching stable tasks creates a useful chance to overlap with separate research. Independent criticism is a separate benefit worth considering for a consequential challenge to a frozen result, even when it adds latency. This is a break-even judgment from the work structure, with no cheaper model comparison claimed.

## Relation to current tooling

The later [Researcher Harness](https://github.com/rock-solid-sites/ASES/blob/e90b426e01ab8cf523eed234c1279d79429875c4/tools/researcher-harness/README.md) is the existing home for bounded command receipts and manual proof handoffs. Its pinned verification records 19 mock-wrapper assertions and leaves actual tool integration and statement-preserving verification unqualified. The real Lean checks above were direct shell calls in the substrate run. They supply candidate replay fixtures and evidence of the setup gap. Neither history measures the productivity or quality of cheaper-worker offload. [Harness verification](https://github.com/rock-solid-sites/ASES/blob/e90b426e01ab8cf523eed234c1279d79429875c4/tools/researcher-harness/VERIFICATION.md)

## Follow-up: researcher console priorities

Operator supplied a second response from the original session on 2026-11-29 (2026-11-30 local). This is retrospective design feedback after exposure to the Researcher Harness, not a blinded assessment, new run or measured performance comparison. The original session recommends a console centered on the active question, pinned evidence and verified checkpoint. In priority order:

1. Scoped evidence retrieval: exact revision, relevant passages/proof, applicability, counterexamples and unresolved boundaries; full source on demand. Example: distinguish clockless event-level publication from actual physical destination completion at 12d010ea, including stale-branch evidence.
2. Direct proof checking and counterexample search: exact declaration, definitions, imports, allowed axioms and Lean 4.19.0; reject valid but altered statement; return replayable witness, exhaustive bounded result or unknown.
3. Verified checkpoint/recovery: serialized check/publish/public readback and concise active resume pointer; revision-checked tracker section mutation conflicts rather than overwrites concurrent changes.
4. Separate experiment preparation and execution: specify whole-pair positive control, delayed-destination countercase, exact observation and positive/negative/inconclusive outcomes; execution admission remains separate and bound to candidate revision and envelope.
5. Asynchronous handoff for stable batches: immediately return handle, later checked proof-only patch or remaining goals; changes to premises return for research judgment. Tiny repairs or changing observation contracts may not justify delegation; independent criticism has distinct assurance value.

The agent prioritizes deterministic automation ahead of worker delegation and asks for actual workspace capability qualification and distinct tool, wait, review and model usage measurements where exposed. Proposed comparison is frontier effort per accepted finding with scope and assurance matched; no savings, effort-level or performance claim follows from the feedback. The 19 mock-adapter assertions in the current harness do not establish real-tool or statement-preserving integration.

This is a coordinator summary of the operator-supplied response, not an independently retrieved transcript. Preserve the distinction between the original same-run observations above and this post-exposure design recommendation.
