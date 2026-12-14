---
title: Completion dependencies and positive progress for the pair holder
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Feedback-qualified-Y-storage.md
  - docs/research/kernel-0/substrate-reduction/Protected-read-write-handoff.md
  - docs/research/kernel-0/substrate-reduction/Transition-acknowledged-changed-cells.md
last_updated: 2026-11-30
---

# Completion dependencies and positive progress for the pair holder

An endpoint can wait for protected receiver readiness, but its evidence must be available while the public observation port is closed. Waiting for a read through that same closed port can deadlock the very first legal pair install. A similar cycle occurs if a two-phase receipt certifies terminal command release but release waits for publication that needs the receipt. These can be rejected in a small effect-dependency model before choosing physical test resources.

## Exact criterion for one monotone episode

Fix one phase, its prior retirement, captured offer, predecessor and resulting decision. Give every relevant occurrence its own label. Use a finite event set with each event at most once. Each enabling condition is a positive Boolean formula in the earlier occurrences and initially supplied facts. Enabling persists until occurrence. In this model a finite execution is any sequence of enabled events. It represents independent scheduling within the stated dependencies and no hidden timing restriction. A physical signal that can deassert or be consumed needs separate events or a richer state model before applying this criterion.

Starting with the supplied facts, repeatedly add every event whose guard now holds until no addition is possible. Call the resulting set `C`. Every executable prefix is contained in `C` by induction on its steps. Conversely each layer of new enabled events can occur one by one, since the positive formula cannot become false as others in the layer occur. This realizes all of `C` in some finite execution. Thus a target is possible exactly when it is in `C`. A required visible predecessor `a` is necessary for a target `b` in every execution precisely when `b` is absent from the closure with `a` withheld. Check positive reachability with `a` supplied by its legitimate path as well. Reject a route that makes `b` safe merely by making it impossible.

For conjunctive guards with an acyclic dependency graph the withheld-event test reduces to ancestry. If `a` is not a strict ancestor of `b`, all strict ancestors of `b` can run and then `b` can occur before `a`. The point generalizes to disjunctive certified paths. If any alternative guard remains possible while the required occurrence is withheld, the aggregate evidence fails. A sound alternate path can establish a genuine proxy through causality or a separately justified timing relation. Old-level equality at the wrong sink is not such an alternative. For a retirement event, the phase-specific claim it witnesses includes irreversibility or harmlessness of all old consequences up to reuse. The graph test alone does not establish that a measured low deserves that label.

## Separate settlement from exposure

A proposed positive ordering for one changed Y is:

```text
complete authentic offer in protected local slot
  → reservation and old consequential uses closed
  → capture and qualified current decision
  → command reaches actual Y input
  → self-retaining Y storage and actual Y read inputs settled
  → Y receipt at join, with X receipt or confirmed unchanged X
  → protected result acceptance
  → new observing transaction may enable actual port
```

With the live NAND port, settled `q_p,b_p` are before the enable-controlled NAND action. They have physical values while outputs `z_0,z_1` remain spacer. Sense at the protected read inputs, have a closed internal staging receiver acknowledge those inputs, or prove a source-to-input timing relation. The public consumer's first valid rail is produced after the guard opens. Substituting that rail for prepublication input settlement gives the unseeded cycle `pub → read-enable → valid output → E_Y → JY → pub`. Even an indefinitely held good offer cannot seed it. Temporarily opening the public gate early weakens the observation contract. The protected staging path may see input data before publication if its only consequences are readiness and retained work under this phase.

This also explains two distinct notions of early completion. Marking local self-retention before read readiness is safe for withdrawal of the storage command, provided the self-retention proof holds, and is insufficient for a read that could reach an unsettled Y input. A filtered indication from a local receiver can establish data storage even if an additional passive consumer has not yet got its copy. If that additional consumer remains closed and obtains the correct whole image on its own capture, it need not be a prerequisite of the authoritative commit. The causality argument must use the actual terminal consumer promises. [Protected port analysis](Protected-pair-port-retirement.md)

## Two-phase retirement and loss

In the high/low protocol, if the positive receipt reports stable storage with the command still held, the holder can publish and then request withdrawal. The separate low at the join certifies completed withdrawal. The changed-cell protocol uses a *single* receipt transition for a stronger event and needs a different order:

```text
storage self-retaining → local command release → actual release retired
  → terminal endpoint receipt → join → publish
```

A retained phase may own local release without requester or publication. Reusing `publication → holder sends release` from the earlier protocol gives another unseeded cycle. An endpoint that genuinely cannot release until publication therefore needs separate positive and terminal receipts or a changed ownership boundary. The serial proof must establish that all unchanged endpoints start retired. A stutter or denial can publish without either cell receipt under the qualified no-write path, but still needs an attributed result. With only physical data edges in the graph, both outcomes can be unreachable.

The post-capture loss test is a progress condition in addition to safety. Remove future executor signals from the available facts and events after protected capture. With locally owned writes and protected result delivery, the remaining set still reaches the exact outcome for each authorized fixture and can retire it. If any required ready, release or result acceptance depends on a disappeared caller, the model can pass origin safety while having no such positive run. Prior to capture, an incomplete competing slot has no resource ownership. Its partial data must not be a prerequisite for a different complete offer's capture. The actual result-retirement path can accept a surviving local receipt even if the original source drops its reply. A promise that the lost caller receives the reply would be a stronger interface.

## Use in candidate assessment

For each hardware or netlist stage, write the actual accepted event, its guard sources, and whether each edge is a causal dependency, a bounded timing assumption, an initial fact or a trusted macro property. Include the disabled and opposite-polarity paths. Compare with three first-episode structural checks before a physical run:

| Question | Cheapest discriminating omission |
| --- | --- |
| Does set release actually need the sustaining feedback? | Withhold `b_u↓` while delivering every other allowable event. `S_n↑` must be impossible on the causal NAND path. If an alternate timed route allows it, that route needs the pin inequality. |
| Can the holder decide with Y transport withheld? | Hold the exact Y sink input or terminal receipt separately. Publication may not report a stronger completion than the applicable reference observation. Grant/read acceptance at that sink remains unavailable. |
| Can the candidate complete while all public outputs are still properly guarded? | Supply a stable authentic offer and the device's feasible response events. Complete private settlement and accept a result without requiring an already enabled public read. Repeat with requester edges absent post-capture. |

**Assurance and status.** The closure and withholding criteria are proofs for a finite monotone episode. They select dependencies and potential counterprefixes. They do not establish that hardware events have the required semantics, that repeats remain faithful, or that a system of mutually exclusive guards may be treated as monotone. There has been no simulator or device execution. A useful later proof target is the exact one-shot dependency table for the chosen implementation, including the two receipt polarities and loss controls. Use an existing independent checker only after the assumptions and statement are frozen and the applicable route is authorized.
