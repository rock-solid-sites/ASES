---
title: How many history witnesses must an online verifier keep?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-handover-order-must-be-fixed.md
  - docs/research/kernel-0/Checking-coherent-cuts-across-independent-positions.md
  - docs/research/kernel-0/Recovery-as-repeated-decisions.md
last_updated: 2026-11-29
---

# How many history witnesses must an online verifier keep?

A completed public trace may have a legal explanation even when a single online witness cannot be fixed at a replacement reply. There is an intermediate question. How many legal candidate histories must a monitor keep if later evidence can choose among them, but the monitor may only extend the histories it has retained? The answer gives a trade-off between early authoritative evidence and the number of explanations a verifier has to keep live. [Public traces and prefix-preserving order](When-handover-order-must-be-fixed.md)

## A finite monitor between replay and a single witness

Let a concrete finite-state model define the input traces the verifier must handle. Let an abstract transition relation carry all relevant state for extending a candidate explanation. An abstract step for one observed input may contain a permitted sequence of internal commits. Specify which candidates are acceptable at each required assertion, including terminating replies, and model the matching of output values explicitly.

A monitor with width k retains at most k candidates. After each concrete input it may keep any set of eligible abstract successors of its retained candidates. At any required assertion at least one retained candidate must meet that assertion. When an earlier assertion must hold in the **same** eventual history, discard candidates that fail it, or preserve the assertion in the reference monitor state. A candidate cannot reappear from a discarded prefix unless an equivalent retained state already has a legal witness with the same continuation behavior.

For a known concrete state and retained candidate set, repeatedly remove a configuration if some admissible next concrete input has no acceptable retained successor set in the current region. Also remove configurations that already fail an applicable assertion. The remaining greatest fixed point gives the exact finite-state criterion for a winning width-k policy. For sufficiency choose a surviving successor set for each input. For necessity, the region in which any successful policy can operate is postfixed under this removal rule. If the monitor sees only a projection of the concrete state, construct its belief from the exact trace semantics, then require one choice on each common observation. A policy seeing unreported concrete events can otherwise overstate what an actual monitor can do. This is the finite automata width question relative to the supplied concrete traces and the reference semantics. [Kuperberg and Majumdar, *Computing the Width of Non-deterministic Automata*](https://doi.org/10.23638/lmcs-15(4:10)2019)

## A tight trade-off at one closed cut

At a replacement reply, suppose N distinct accepted old-work profiles are possible under one public prefix, and each feasible subsequent revelation requires its actual profile to have already been fixed in the abstract pre-replacement history. Assume no candidate can extend to two different revealed profiles. To handle them all, the monitor must still retain a candidate for each profile at that cut. This is true even if it stores an arbitrary amount of unrelated observation history. In the family of n independent pending appends to distinct positions, N can be 2ⁿ if every subset is feasible. Keeping all profiles is sufficient through a later exact reveal at this isolated cut, provided each candidate carries a valid history.

Now add a trusted symbol available by the cut that partitions the N profiles. For each symbol s let Nₛ be the number of profiles it leaves possible. At this cut the exact required width is maxₛ Nₛ. An alphabet of size m gives a lower bound ceil(N/m). If a source can actually issue any balanced authentic partition while revealing no other constraint violations, then that bound is attained. Conversely a claim of width one requires evidence that distinguishes all such profiles at the decisive cut. An unauthenticated note added after the reveal does not split the earlier verifier state.

This is a lower bound on simultaneous **candidate dispositions**, not on the bytes used by a symbolic representation. A compact formula can describe all subsets. It does not certify which subset was actually accepted, and a list of possibilities cannot be used as an execution permit. Recording an authoritative pre-reply cut changes the information available and can make a single witness possible. A design allowing safe deferral can instead change the required assertion. [Recoverable owner selection](Recoverable-owner-selection.md)

**Disposition.** For audit questions, distinguish a legal completed explanation, an online complete set of candidate explanations and a uniquely grounded effect decision. The right checker depends on which claim a Work Unit relies on. The decisive future native obligation remains identifying the real effect boundary and obtaining evidence there. No new runtime trial was used.

## Mechanized obligations

The [Lean proof](proofs/IncrementalWitnesses.lean) checks that each retained candidate inherits an abstract prefix and that a future outcome requiring an exact candidate forces that candidate to survive the earlier cut. Run `lean docs/research/kernel-0/proofs/IncrementalWitnesses.lean` on Lean 4.19.0. Both theorems checked without additional axioms. The finite game criterion and counting trade-off are deductive arguments.
