---
title: Publishing through a common visible effect
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/When-split-authorities-can-publish-separately.md
  - docs/research/kernel-0/substrate-reduction/Minimum-observer-pause-for-a-split-publication.md
last_updated: 2026-12-01
---

# Publishing through a common visible effect

Independent irreversible effects can sometimes implement one atomic change at a declared set of current observation surfaces. This requires a single effect event to switch every changing surface together. Whether an installer can arrange that event has a simple condition for conjunctive observers and is NP-complete for small monotone disjunctions. The result depends on what the actual effects and their observers expose. [Split publication](When-split-authorities-can-publish-separately.md) · [Accepted obligations and separate effects](Composing-a-continuing-owner-with-separate-effects.md)

## Profile and criterion

Fix one successful compound change with distinguished effect parts. They apply irreversibly one at a time according to a finite precedence order P. After each step the applied set is an order ideal S. A schedule can be delayed at each such cut for reads. The set of structurally possible completed schedules consists of every linear extension of P. Any stricter schedule selected by the implementation must be enforced at the actual effect boundaries. This model has no external revocation, cancellation or extra feasibility conditions. Positive scheduling and custody requirements are supplied separately.

Each changing surface j returns either its old or new value, with a known monotone predicate fⱼ(S) saying that it returns new. All are old at the empty ideal and new at the full one. Assume any surface can take a complete current read at each stable cut, and that all reads share one required real-time order. Ignore surfaces whose old and new values are observationally equal. The abstract reference has one change between invocation and reply and permits all these reads. Physical effects that are independently observable or that authorize another consequential action within the interval must enter the model with their actual observer contract.

A schedule refines the atomic read contract exactly when one of its steps moves from all-old to all-new. If any intermediate cut has a mixed vector, read a new surface then an old one while that cut persists. Their order has no single abstract switch. If no mixed vector occurs, monotonicity keeps the full vector old before its first transition and new afterwards. This supplies the required switch. If a separate certified event fixes the abstract cut, it has to coincide with the switch for any independently interposable comparison. An accepted-obligation reply with a distinct declared meaning does not by itself fix the effect cut.

Equivalently, some schedule works iff there are an ideal I and an eligible part p∉I with every predicate false on I and every predicate true on I∪{p}. Extend the ideal first, apply p, and complete the remainder in topological order. Earlier and later cuts are taken care of by monotonicity. This criterion allows a design to stage real effects before the observed switch where every promised surface remains old. It makes no claim that the actual complete disposition is already settled there. If a terminal exact receipt includes every part's irreversible application, that receipt still requires every part to have applied when issued.

If the implementation must preserve *all* linear extensions, then the predicates must agree on every ideal. Every ideal is reachable, and a differing pair on one produces the mixed observation. This version can preserve arbitrary effect scheduling only where the views already switch together. Establishing one possible order is insufficient under a promise of independent acceptance that permits the other schedules.

## One fixed conjunction per surface

Suppose fⱼ means that every part in a nonempty fixed support Aⱼ has applied. The switching part p must belong to every Aⱼ. Immediately before p, every other required part must already have applied. Hence no member of the union of the supports other than p can depend on p. These conditions suffice. Take I to be the predecessors of p together with the downward closure of all required parts other than p. It excludes p, enables it, and every surface is still old because it requires p. After p all surfaces are new. This gives a finite test against the published support graph. In the simplest case, a single read exposing each individual part implies disjoint singleton supports and no such p for a compound change of two or more distinct parts.

## Small monotone disjunctions can make finding a switch hard

In a finite explicit graph with predicates represented by monotone formulas, guessing I and p and checking the criterion is polynomial. The decision is NP-hard even with no precedence edges and monotone disjunctive terms of size at most two. Reduce satisfiability for a formula in conjunctive normal form with nonempty clauses. Create independent effects tᵥ and fᵥ for the two literals of each variable, and an independent effect p. Use three kinds of surfaces. Their predicates are as follows.

- One surface is new exactly after p. This forces the common switching step to be p.
- A consistency surface is new after p, or if both effects for any one variable have applied. Keeping it old before p requires choosing at most one literal per variable.
- Each clause has a surface that is new after p and after at least one of its literal effects. Every such surface is new immediately after p precisely when the earlier consistent literal selection meets every clause.

A satisfying assignment applies one effect per variable according to the assignment, then p, then the remaining effects. Before p all surfaces are old and after p they are new. Conversely a valid switching prefix picks a consistent set of literal effects hitting each clause, which extends to a satisfying assignment. This is a claim about the existence of a schedule over the declared observation functions. It neither puts a solver into Kernel-0 nor ensures the selected schedule is robust to loss, retry, or admission of previously armed conflicting effects.

**Disposition.** An implementation can avoid a wider atomic install when its effect schedule has and enforces a common visible switch under the declared observations. A protected selector and observers that use immutable preparations are another way to provide one cut. Where consumers can see genuinely partial outcomes, stronger atomic observation needs a different enforcement or view contract. A compound accepted-work interface can instead expose typed partial dispositions and a separate exact terminal result.

**Basis and cheapest falsifier.** These are hand deductions and a satisfiability reduction for one successful change and monotone binary views. Leave one companion surface old after the independently observable switch, then read the new surface followed by the old one. For a positive example with a shared prerequisite, complete the nonswitching preparations while checking old views, then apply the common step and check each new view. This example is a proof obligation only. No implementation schedule, runtime, or proof checker was run.
