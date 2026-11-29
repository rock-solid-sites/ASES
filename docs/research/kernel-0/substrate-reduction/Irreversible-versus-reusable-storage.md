---
title: When can the authoritative holder use only irreversible storage?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Combined-event-level-realization.md
  - docs/research/kernel-0/substrate-reduction/Irreversible-issuance.md
  - docs/research/kernel-0/State-elimination-under-partial-contracts.md
last_updated: 2026-11-29
---

# When can the authoritative holder use only irreversible storage?

The bounded Kernel-0 law permits arbitrarily many successful flips of one work bit under an unchanged grant. A finite stock of write-once bits cannot preserve those histories, even if it can implement all of the irreversible issuance rules. For a finite exact observation interface, irreversible storage alone suffices at the state-representation boundary exactly when distinct observable states cannot cycle back to one another.

## Why finite one-way state runs out

The [issuance analysis](Irreversible-issuance.md) shows why spentness can naturally move through a one-way structure. R129 distinguishes a transition being available from its actual occurrence. The following argument uses required **possible** execution traces of arbitrary finite length. It makes no scheduling or eventual-success assumption for any one request. [R129](../../historical-idea-recovery/RESEARCH-QUESTIONS.md#r128r129--structural-research-interface-and-substrate-falsification)

Suppose all trusted variable state used to distinguish a current view consists of b bits, each of which can change only from zero to one during one run. Every transition to a different required observation class changes at least one bit. Otherwise the retained representation would have to support two different required observations or future response behaviors without any other distinguishing evidence. The count of set bits strictly increases at each such step. A trace has at most b observably changing steps from a fresh zero state, regardless of representation or combinational logic. More generally any monotone encoding into a finite partially ordered physical state space is limited by its longest strict chain.

Now establish work, grant X rights to one lane, and leave y=0. Authorized flips of x can alternate indefinitely in the pinned law. Every finite list of these requests has one correct successful reference execution, including in the coupled profile. If a concrete realization loses all such runs beyond b flips, it fails the required positive trace coverage. Retiring or exhausting the holder after b changes can still preserve safety, but it changes that interface. Recovering arbitrary repetition requires a reusable physical distinction, replenishable or unbounded state, or another contributing source of trusted mutable information. The represented work bit can be stable while no event occurs. The argument does not require an idle process, clock or autonomous oscillator.

For a profile promising at most T positive flips from a fixed initial value, T write-once bits are sufficient and necessary just for this trace. Set one additional bit per completed flip and decode the parity of the count. Such unrolling replaces reusable storage with linear growth in state sites. It does not eliminate occurrence, full publication or consumption of an authorized event. A one-bit reversible holder instead suffices for the authoritative work value alone.

## Exact finite-state criterion

Fix a total deterministic reference observation interface. Remove distinctions between states whose entire required future behavior agrees, using the [exact quotient construction](../State-elimination-under-partial-contracts.md#the-fully-specified-case). Include explicit reads in that interface when they are promised. Ask for an injective representation of the reachable quotient states at protected quiescent cuts, with each reference transition encoded as a monotone update of finite write-once bits. Assume fixed guard/effect logic and a protected publication boundary so bits need not appear atomically during physical installation.

- **Necessity.** A directed cycle through two or more distinct quotient states can be repeated as a finite input history of any length. Each changed state on the cycle needs a strict move in the concrete physical state. Finite write-once storage cannot supply those moves.
- **Sufficiency.** In the absence of such a cycle, reflexive reachability on quotient states is a partial order. Encode state s by the set of states that reach s. If s can transition to t, every predecessor of s is a predecessor of t. Distinct states cannot have equal predecessor sets, because equality implies mutual reachability. Thus finite subset storage realizes the state progression using only additions. A topological rank written as a prefix of set bits gives another construction. Denials and committed stutters can preserve the authoritative bits while emitting different attributed signals under the reply contract.

This is equivalence for the declared representation problem. Extra retained completion history, reconnecting media and indistinguishable but not fully specified behaviors need their separately defined contracts. A monotone code can require several cells to move for one event. Without a protected observation boundary, those physical intermediate values can fail the same whole-effect law as in the [torn-publication result](State-encoding-without-an-atomic-write.md).

## Width and depth both matter

State count and longest strict path yield separate lower bounds for one-way bits, and taking the greater of the two need not suffice. Let a finite order have a bottom, four different middle choices, their common successor and a top. Every path through a choice has three strict steps. Seven states and depth three each yield a lower bound of three bits. Yet in three one-way bits every such chain starts at weight zero, visits its middle choice at weight one and finishes at weight three. Four distinct choices cannot all have weight one. Four bits do suffice. Represent choices by 0001, 0010, 0100 and 0011, their successor by 0111 and top by 1111. Encoded comparability between some choices does not permit an unauthorized transition between them. The fixed transition law still enforces the actual allowed edges.

[IrreversibleStorage.lean](proofs/IrreversibleStorage.lean) proves the strict-trace lower bound, monotone predecessor encoding, the distinguishable Boolean flip, and the four-choice obstruction and construction. The result separates currently irreversible authority from repeatable application state. No physical one-time medium or changing-state hardware was tested.
