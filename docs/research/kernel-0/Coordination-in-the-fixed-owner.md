---
title: Which fixed-owner choices can transition structure settle?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
last_updated: 2026-12-14
---

# Which fixed-owner choices can transition structure settle?

**Decision.** Do not introduce a general coordination instruction on the evidence of this owner. A fixed relation can specify all incompatible fresh acceptances and the one direction of precedence that remains. Enforcing that relation still requires a protected dependence wherever two independent successes would contradict it. A transition graph describes which histories are legal. It cannot by itself prevent two isolated paths from reporting incompatible successes.

## Prior results and the new question

[Conflict indistinguishability](substrate-reduction/When-conflicts-need-shared-evidence.md) already gives the private-path impossibility. [Merged effects](substrate-reduction/When-physical-effects-can-merge.md) requires a legal order with exact replies. [Contended selection](Progress-at-a-contended-owner-selection.md) explains when a stronger progress promise implies consensus. [Conditional insertion](One-conditional-insertion-for-the-fixed-owner.md) derives the changes that invalidate each prepared effect.

Here we invert that last result. Given a set of individually successful preparations from one predecessor, **which sets can all keep their original replies?** For this owner the answer has a small fixed description. This yields an exact bound on one static representation and a counterexample to reducing it to one domain per request.

## Profile

Use the [owner source](guarded-owner/owner.py) at [7b2d423](https://github.com/rock-solid-sites/ASES/blob/7b2d423713080822461aa11cf07f33fb81a27310/docs/research/kernel-0/guarded-owner/owner.py). Work at the logical offer boundary. Treat different invocations as distinct even when they carry identical bytes. The native launcher may serialize some pairs already. Such serialization counts as a supplied restriction.

Fix a reachable committed view. Keep only calls that individually produce a fresh mutation from it. Require the same first-success status, returned value and durable binding for each. No outside publication, delivery promise, failure or intermediate observer is included in the batch. The intended merged view is the union of the prepared facts in the conditional-insertion encoding. This is a test of possible serial explanation, not permission to publish a partial view. It does not cover reads, historical replies or refusals.

Write I(p,k) for an increment at position p with free key k, C(p,k) for a claim, R for a legal selection advancing P, and S for first settlement. Position keys are local. Q has a permanent route. If a claim exists, fresh C is impossible. If no claim exists, S is impossible.

## Exact batch criterion

For calls that all overlap at a common instant, the original fresh successes are jointly explainable exactly when all these conditions hold.

| Resource or distinction | Allowed in the batch | Why a second success would fail |
|---|---|---|
| Increment ordinal per position | At most one I at P and one at Q | Both prepared the same next ordinal at the same position |
| Shared claim | At most one C across P and Q | Capacity is one and never reused |
| Local key (p,k) | No I and C using the same local key | The second would find an occupied binding |
| P route selection | At most one R | Both prepared against the same predecessor route |
| First settlement | At most one S | The second would return retained |

**Proof of sufficiency.** Place the worker mutations first in any order. Different positions have different counters. A claim with a different local key changes neither counter. Only one claim can be present in the batch. Thus every worker gets its prepared reply. A settlement, when enabled, concerns an existing claim and can be placed independently. Select the new P route last. No earlier mutation changes its expected predecessor. The resulting facts are exactly the proposed union. Necessity follows row by row, including repeated identical calls whose second reply would cease to be a first success.

**Tight width.** At most four fresh mutations can retain their replies, because C and S cannot both be prepared. At initialization with two keys per position, I(P,0), I(Q,0), C(Q,1) and R(0→1) attain four. This is a semantic width, not a throughput prediction.

## Where ordering remains

For a compatible batch the only forced direction between different mutation classes is

    every fresh P worker effect  →  selection replacing that P route

Q effects and settlement have no such edge. If the caller requires every permutation to preserve all prepared replies, exclude R together with any P worker mutation. All remaining permutations work by the same proof. If additional precedence constraints are supplied, a serial explanation exists exactly when their union with the forced edges is acyclic. Any topological order then works. This claim keeps the same predecessor and excludes intermediate observations.

In particular an overlapping old X increment and replacement may both succeed with X first. If replacement returns before a fresh X invocation, real time forces the opposite order and stale success is impossible. A previously queued request that has yet to pass the actual protected decision after selection must also fail the fresh guard. The batch theorem cannot backdate that decision. This is why order at the effect boundary matters even when the two final stored fields could be written independently.

## How much fixed conflict structure?

Measure one implementation class precisely. At the empty initial view give each offer a fixed set of labels. Two distinct invocations are forbidden together exactly when they share at least one label. Preserve all compatible pairs. Labels express symmetric incompatibility only. The P-before-R order is handled separately. This counts abstract labels, not storage bits, locks, processor instructions or independent physical arbiters.

For N ≥ 2 keys per position, the **minimum is 2N + 4 labels** for the overlap criterion.

- Use one ordinal label for each position, one global claim label, one selection label, and a local key label for each of the 2N position/key pairs. An increment takes its ordinal and key labels. A claim takes the global claim and its key labels. Selections take the selection label. Settlement is disabled at this view.
- For the lower bound, each I(p,k) versus C(p,k) must share a label. That label cannot cover any different increment or claim because it would forbid a compatible cross-key pair. This forces 2N distinct labels. Two differently keyed increments at each position need a further common label, distinct across positions. Two different claims need another label. Two legal selections from 0 to 1 and 0 to 2 require a label separate from every worker. These obligations attain the construction.

At N = 10,000 this gives 20,004 logical labels. They can be generated as tagged keys without allocating 20,004 resident objects. A single label per offer cannot be exact. I(P,0) conflicts with I(P,1), and I(P,1) conflicts with C(P,1), yet I(P,0) is compatible with C(P,1). Equality of a single label would incorrectly make conflict transitive. A single owner can still serialize everything if preserving this independence is unnecessary.

**Sensitivity control.** Requiring every order to work changes the graph. At the same initial view, use the 2N worker key labels, the two ordinal labels and the global claim label. Give R the P ordinal label and every P key label. This excludes every P worker and other R calls while keeping Q independent. The worker-only lower bound still applies, so 2N + 3 labels suffice and are necessary in that metric. The stricter policy uses one fewer distinct label but greatly increases the selection footprint. Label count alone is a poor proxy for total cost.

## What static structure cannot supply

Suppose both P and Q must succeed when each alone requests the free claim. A purely local transition path given the same private observations in the combined execution cannot know it must yield. Fixed priority also needs evidence that the higher-priority contender is absent or excluded before the lower-priority success. A fixed permanent assignment to P avoids the race by removing Q's required solo success.

A trusted owner, a common indivisible acceptance point or previously transferred exclusive eligibility can supply the dependence. A transferred right must be available under the required solo-progress contract. The fixed label construction alone cannot grant it. Likewise, checking multiple labels separately and then writing without protection can admit a conflicting race. The [separate-checks argument](When-separate-checks-prove-one-legal-effect.md) applies.

**Research consequence.** The candidate minimum for this profile is protected enforcement of conflict and precedence where the contract requires them. No global coordination opcode, whole-engine total order or wait-free service follows. Conversely, removing all protected dependence would change the observable contract. The next proof target is the exact batch criterion over reachable views, including the repeated-call controls. A separate refinement obligation must connect actual concurrent publication and its observers to that criterion.

**Status.** Source-based paper derivation. No new execution, mechanized proof or adoption decision.

[Settlement across arbitrary fixed-owner histories](Settlement-across-owner-histories.md) examines a separate obligation. An unrelated increment must preserve both active and settled claims across the entire history.
