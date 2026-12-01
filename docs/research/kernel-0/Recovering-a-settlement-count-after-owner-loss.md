---
title: Recovering a settlement count after owner loss
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Retaining-settlement-evidence-at-separate-owners.md
  - docs/research/kernel-0/Surviving-content-at-handover.md
  - docs/research/kernel-0/Selecting-a-partial-settlement-under-uncertainty.md
last_updated: 2026-12-01
---

# Recovering a settlement count after owner loss

An exact historical total can survive known receipt loss with less retained evidence than is needed to recover every named outcome. The sharp bound depends on the largest total the missing owners could have contributed. The surviving receipts and the extra evidence must refer to the same closed obligation.

## Bounded counts at a closed cut

Fix one accepted obligation with a stable partition of distinct effects among owners. At its declared final cut, owner $i$ reports a count $x_i$ in the integer interval from zero through $k_i$. Every vector in the product of these intervals is feasible. Each contribution counts its own parts once. The consumer requires the exact total $T=\sum_i x_i$. The qualified surviving local observations disclose their exact contributions.

Let $\mathcal E$ be the nonempty declared family of possible erased owner sets. The identities of missing owners are observable. One additional protected symbol derived from the entire vector can be retained at the cut and remains available throughout that loss family. Define

$$
B=\max_{E\in\mathcal E}\sum_{i\in E} k_i.
$$

The smallest alphabet for that extra symbol has exactly $B+1$ values.

## Exact bound

Choose an allowed erased set attaining $B$ and fix the vector outside that set. Within the erased set, every integer total from zero through $B$ occurs. One can allocate that total by filling each bounded contribution until the remainder is zero. These $B+1$ totals require different answers with identical surviving local data. Thus the retained symbol needs at least $B+1$ distinct values.

For a matching construction retain the remainder $r=T\bmod(B+1)$. After an allowed loss let $S$ be the sum of the verified surviving contributions. The missing total is in $[0,B]$ and has remainder $r-S$ modulo $B+1$. The unique representative in that interval gives the missing total, so the decoder adds it to $S$. The same symbol works for every allowed erasure set. For one bit per owner and up to $f$ losses, this needs $f+1$ symbol values when at least $f$ owners exist and any $f$ may be lost. The remainder can be prepared by a qualified joint observer with the exact accepted contributions.

## Which claims the total can support

With two missing one-bit owners, the histories in which only one or only the other applied have the same total. Recovering the names under that same loss would require distinguishing all four missing bit vectors for fixed survivors. An exact total supplies an aggregate observation within its declared contract. Any claim consuming named past effects as a premise still needs evidence that distinguishes the relevant histories. [Exact selection of named parts](Selecting-a-partial-settlement-under-uncertainty.md)

Stale but authentic data is a different fault from an identified erasure. With two bits, a one-loss budget and the true closed vector $(1,1)$, the retained remainder is zero modulo two. If the remaining site supplies a zero from an earlier cut, recovery can compute zero and find it compatible with its arithmetic. Binding the surviving contribution to the intended obligation and final cut is therefore an independent condition. A receipt whose binding fails can consume the erasure budget if the loss model allows that additional erasure. [Version binding and admitted loss](Surviving-content-at-handover.md)

## Scope and verification

The bound follows from a hand counting argument and a constructive decoder. It depends on the feasible product, the sound classification of erasures and protected custody of the remainder. Restricted reachable outcomes can change the lower bound. Overlapping accounting scopes need an independently established contribution rule before their numbers can be added. The cheapest control fixes all survivors, varies the erased contributions through their full interval and then supplies a single authenticated piece from the wrong cut. The next comparison is between composing fixed historical summaries and selecting one lawful plan over overlapping current owners.
