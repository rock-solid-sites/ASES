---
title: How hard is it to check a history without the replacement order?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Repeated-handover-histories.md
  - docs/research/kernel-0/When-handover-order-must-be-fixed.md
  - docs/research/kernel-0/Native-acceptance-and-recovery-boundaries.md
last_updated: 2026-11-28
---

# How hard is it to check a history without the replacement order?

When the replacement order is supplied, the earlier history checker can assign each observed call to its earliest legal phase. If that order was lost, even small ambiguities in the observations can make finding a legal explanation hard. Exact current-tenure labels give a different and tractable case. [Known-order verification](Repeated-handover-histories.md)

## Interface

One Work Unit position has a distinguished initial phase and a set of different named tenure incarnations, each installed by one completed replacement. No tenure label is reused. The replacements can take effect in any order compatible with the observed precedence graph. Every read-only probe has a nonempty set of labels under which its observed reply is legal. The precedence edges may come from call intervals or separately attested local decision orders. No other per-phase state is modeled. An explanation chooses a total order extending those edges, with each probe after the installation of an allowed label and before the next replacement.

The problem is in NP with an explicit finite input. A total order can be checked by tracking the current label and checking each edge and observed reply. When real-time precedence was obtained from call intervals, an explanation can be placed in those intervals by the same construction as the known-order checker. Missing effect events or unauthenticated causal links can still make an accepted explanation unsound for the actual implementation.

## Exact observed tenure gives a graph check

When every observed probe has a singleton allowed set, assign each event to its named phase block, put the replacement in its own block and add edges from that replacement to its block's probes. The initial phase has no replacement. Every real edge crossing two blocks induces a directed edge between their labels. Add edges from the initial block to every other block. Two tests are sufficient and necessary:

1. Every block's internal precedence graph, including the new installer edges, is acyclic.
2. The induced precedence graph of distinct blocks is acyclic.

Any legal history has consecutive blocks under this non-reuse contract, and necessarily satisfies both tests. If they pass, topologically order the blocks, then their contents, and concatenate. Each probe then sees exactly its observed phase. This needs only a constant number of graph passes over the explicit input. A witness can expose a cyclic pair of required block orders even when the original event precedence is itself acyclic. For at most m ambiguous probes of two possible labels each, enumerate at most 2ᵐ assignments and use the same check. A full phase witness is optional if other observations already pin a consistent block order.

## Two possibilities are enough for hardness

Reduce the NP-complete Betweenness problem. An input triple (a,b,c) of distinct labels requires b to lie strictly between a and c in the unknown permutation. Make one mutually overlapping replacement for every label, plus the distinguished initial phase. For every triple add an independently ordered three-probe chain with allowed sets

```
{a,c}  →  {b}  →  {a,c}
```

The chain is feasible for a chosen replacement order exactly when one of a,c is installed before b and the other after it. Indeed the outer probes cannot both see the same label around the middle label, since each phase occurs once. Conversely each feasible triple can place its probes in the prescribed three phases and preserve its chain. Independent chains can be interleaved within the chosen blocks. A history is explainable exactly when the Betweenness instance has a solution, proving NP-completeness even with no search over application updates or authorization failures. The three-probe equivalence is checked in [Lean](proofs/UnknownHandoverOrder.lean). The reduction and certificate-size claims are deductive. [Opatrný, *Total Ordering Problem*](https://doi.org/10.1137/0208008)

The reduction uses verified per-owner order edges between overlapping calls. It does not claim that arbitrary disjoint precedence chains can be supplied by wall-clock intervals alone or that the pinned native Work Unit API exposes these probes. A known filter returning a truthful Boolean membership observation could have this contract without returning the exact phase. The applicability question is what the actual observation certifies. In particular a historical acceptance reply does not necessarily identify the phase current at the time of the reply.

**Disposition.** A useful capture can name exact authoritative tenure at the checked decision or supply authenticated relevant precedence. A trusted replacement sequence gives the prior efficient checker directly. Where either form is missing, use a verifier for the actual observation alphabet, and distinguish possibility of a history from proof of its real order. No new runtime traces or benchmark samples were generated.
