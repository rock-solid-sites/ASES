---
title: Settling with interdependent owner evidence
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Selecting-a-partial-settlement-under-uncertainty.md
  - docs/research/kernel-0/Grounding-delegated-authority.md
  - docs/research/kernel-0/Composing-owner-progress-under-shared-scheduling.md
  - docs/research/kernel-0/Recovery-as-repeated-decisions.md
last_updated: 2026-12-01
---

# Settling with interdependent owner evidence

A split owner can guarantee progress toward exact partial settlement when the evidence it can acquire leaves a common lawful plan in every reachable final observation. The acquisition rules need grounded prerequisites and service under the composed scheduler. A closed cycle of evidence requests can defeat progress even when each owner has already retained its own exact terminal result.

## Fixed historical facts and positive acquisition guards

Fix one accepted obligation, the possible histories at recovery, and the family $L_h$ of lawful exact selections in each history $h$. Keep the history set nonempty. The [partial-settlement criterion](Selecting-a-partial-settlement-under-uncertainty.md) characterizes when one choice is valid for every history still feasible. Here the family $L_h$ stays fixed during evidence collection. Qualified prior closure and custody keep the choices available under the promised service envelope. The query phase observes facts and leaves the effect and authority state alone.

Suppose the authorized evidence interface has a finite collection of one-shot queries. A query's eligibility depends only on already observed, retained results. Each route to eligibility specifies a conjunction of such results, and multiple routes may enable the same query. Once enabled, it stays enabled until the collector obtains its result. Each successful query gives a fixed result $r_q(h)$ in the underlying history, authenticated and bound to the exact obligation, part or cut it describes. A certified negative answer counts as an observation. Silence and response timing carry no independent evidence in this profile.

For a given $h$, start with the authenticated observations already available. Repeatedly add the bound $r_q(h)$ for each newly enabled query. Let $C_h$ be the resulting saturated observation set. This reuses the least-closure argument for [grounded authority](Grounding-delegated-authority.md). Here the rules describe how a collector can obtain an observation. The truth of a claim still needs an actual bound result from its qualified source.

## Exact decision after acquisition

Let $B(T)$ contain every initially feasible history consistent with the results recorded in transcript $T$. There is a guaranteed safe settlement policy in this profile precisely when

$$
\text{for every feasible }h,\qquad \bigcap_{h' \in B(C_h)} L_{h'} \ne \varnothing.
$$

Every transcript obtainable in $h$ is a subset of $C_h$. Induct over the actual acquisition order. The initial observations are already in the closure, and prerequisites for the next query remain present there. Its bound result is therefore also in the closure. A choice at any earlier transcript must be lawful for at least all histories in $B(C_h)$, because those histories agree with every recorded result. Extra elapsed time cannot distinguish them under the stated interface.

For sufficiency, service enabled authorized queries until none remain. Their actual positive prerequisites persist and each returned value extends the retained transcript. This computes $C_h$ without knowing $h$. At saturation choose any common lawful plan, then use the root's protected exact settlement step. The proof still uses qualified scope, future service and actual control of omitted delivery at that step.

This test needs only enough evidence to find one common plan. Some queries can remain inaccessible without preventing settlement. A usable route needs a derivation from the observed facts for the results it actually depends on. Cycles elsewhere in the query rules can coexist with that derivation.

## Service bound and a stalled control

Suppose all queries enabled at the beginning of a round can obtain their qualified responses in at most $\Delta$ elapsed time in the actual composition. Let $d$ count the nonempty rounds until saturation. Collection takes at most $d\Delta$. Add the separately qualified bound for the protected root decision if the interface promises a bound on settlement itself. A chain of $d$ receipts with each service taking the full budget attains the collection bound. A serialized service that gives a bound for each query in that schedule can use the sum over its served queries. Ordinary weak fairness gives eventual acquisition for persistently enabled queries. A time promise depends on the stronger service bound. [Transporting progress premises to a shared scheduler](Composing-owner-progress-under-shared-scheduling.md)

Two effect owners A and B have each retained an exact bound outcome. Exactly one part applied, and both old paths are closed. The root's only initial result gives the count of one. It must select the one named applied part. If reading either receipt requires the other owner's full receipt, both eligibility rules lack a starting premise. The saturated transcript is still the count. The two possible histories require different selections. Fairness permits this stall because neither query is enabled. Make one exact historical outcome independently readable and the root can distinguish the two histories. The control uses only a historical read.

## Scope and verification

A shared progress failure can arise from prerequisites for seeing stable evidence even when the underlying actual effects and their services factor. A split need only preserve a reachable sufficient set of qualified observations and the final protected decision. It can retain local historical read routes under continuing ownership.

The argument is a hand deduction under the finite positive-acquisition profile. Its cheapest falsifier for a proposed interface is the two-owner cycle with both underlying receipts already held, followed by a positive control with one independently readable exact receipt. Transient grants, choices that change when evidence is collected, shared interference and unactionable outcomes require their own transition model. A successor question is which effect-side actions may safely acquire missing evidence when the lawful plan family changes during collection.
