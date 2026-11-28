---
title: What can recovery repair without learning an external outcome?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Recovery-as-repeated-decisions.md
  - docs/research/kernel-0/Budgeting-for-unresolved-external-attempts.md
  - docs/research/kernel-0/Recovering-cancellation-without-retaining-every-attempt.md
last_updated: 2026-11-29
---

# What can recovery repair without learning an external outcome?

After a lost reply, replaying an effect can duplicate it. A different recovery command can sometimes repair the final state without finding out what happened. Whether it can do so depends on the transformations that the actual effect boundary provides and on whether the contract promises a final value, the original historical outcome, or a bound on physical effects. [Earlier external-effect witness](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-External-Effects.md) · [Unresolved exposure](Budgeting-for-unresolved-external-attempts.md)

## Exact criterion for a blind recovery sequence

Fix the nonempty set B of external states compatible with the retained evidence. Include authoritative values, history that must be preserved and any finite counters needed to check the safety contract. Each recovery action is a partial deterministic transformation. Its domain comprises the states where taking that action is legal. During this sequence no useful new observations are supplied. A legal action must therefore be defined on all of B. Its successor set is the image of B by that transformation. A terminal goal is a specified set T of states that fulfill the selected contract.

There is a finite uniform repair iff a subset contained in T is reachable from B by these legal images. Every word of legal actions traces such a path. Conversely each path supplies a word usable in every compatible starting world and ending within T. For a finite state space of size n there are at most 2ⁿ−1 nonempty subsets to consider. If the trace is nondeterministic, replace each image by the union of every possible successor and require a successor and safety in every compatible state. A feedback channel that actually distinguishes worlds permits a richer conditional policy. This is the observation-free case of the repeated recovery model, connected to synchronization of finite automata. [Repeated decisions](Recovery-as-repeated-decisions.md) · [Volkov, *Synchronization of Finite Automata*](https://doi.org/10.4213/rm10005e)

If every legal action is injective on its domain, no sequence can merge two distinct starting states into one exact target. The composition is injective where it is defined. For example, uncertainty between external balances x and x+1 cannot be eliminated blindly with additions and compensating subtractions whose meaning is a fixed signed delta. Every common suffix leaves the difference equal to one. By contrast a trusted operation that sets a specific value can bring both states to that value. That positive result applies only to the chosen final-state guarantee. It can use another billable request, trigger another notification or overwrite an intervening update unless the actual contract rules those out.

For total finite deterministic actions on a closed state set, if every pair of states can be merged somewhere, the whole set can be merged somewhere. Choose a pair in the current image and compose a word that merges it. The image strictly shrinks, so repeat until it is a singleton. This argument may fail when actions are partial. For three possible states A, B and C, provide three commands, each legal for one pair and mapping that pair to the same target. No command is legal on all three. Each pair is repairable while the full belief cannot make even its first safe move.

## What an immutable outcome rules out

If a prior outcome is part of the required historical reply, include that outcome as an immutable observation in the state. Later operations preserve it. Two compatible worlds with different original outcomes will still require different replies after any common suffix, even if the external application's visible value converges. This includes a lost response's original receipt rank, any charge which cannot be erased, and data that an independent observer already saw. An authorized corrective operation may produce a new acceptable end state. Restoring final state proves nothing about exclusivity of old effects unless the state includes such observations and the safety rule checks each prefix.

A resource controller can exploit a verified state-level repair only when its promise actually concerns the resulting state and its separate budget covers all physical attempts. If the old promise was exact replay or definitive cancellation, the effect owner must supply sufficiently discriminating evidence or the contract must allow a narrower outcome. The native R0–R2 evidence already distinguishes historical F4 acceptance from F3 settlement. Neither status certifies a safe repair transformation for other external systems. [Native rollback result](Native-owner-selection-rollback-result.md) · [Closed epoch outcomes](Recovering-cancellation-without-retaining-every-attempt.md)

**Disposition.** Verify the postcondition and action domains before proposing a recovery retry. The cheap discriminator is whether the candidate mechanism can collapse the two possible external states without an illegal intermediate effect, and which immutable observations must remain distinguishable. No native or provider execution was performed here.

## Mechanized obligations

The [Lean proof](proofs/BlindEffectRecovery.lean) checks composition of injective actions, preservation of immutable observations by a suffix, and the three-state partial-action counterexample. Run `lean docs/research/kernel-0/proofs/BlindEffectRecovery.lean` on Lean 4.19.0. The finite subset-search argument is deductive. No assumptions about a particular external API are mechanized.
