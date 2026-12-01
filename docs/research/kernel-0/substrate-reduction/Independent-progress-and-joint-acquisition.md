---
title: Independent progress and joint acquisition
version: 0.2.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Releasing-supports-after-publication.md
  - docs/research/kernel-0/Composing-owner-progress-under-shared-scheduling.md
  - docs/research/kernel-0/When-recovery-must-make-progress.md
last_updated: 2026-12-01
---

# Independent progress and joint acquisition

When a protected action needs two scopes together, finite duration of each conflicting use does not guarantee a joint opportunity. In an asynchronous model with irrevocable admissions, a policy cannot promise both progress on one scope despite an indefinitely stalled holder on the other and unconditional progress for the joint request merely because every blocker eventually finishes.

## Decision and profile

[Separate support release](Releasing-supports-after-publication.md) lets a released scope progress after a whole publication while another scope remains held, under an independence proof. Earlier [fairness results](../Composing-owner-progress-under-shared-scheduling.md) distinguish local eligibility from global scheduling opportunity. This study asks whether a scheduling policy can create the needed **joint** opportunity without losing independent progress in the stalled cases it cannot distinguish in advance.

Use two exclusive scopes X and Y. A pending request A needs both at one effective acquisition, even if it prepares in advance. A single-scope use holds its scope until its own terminal step. The shared policy can control admission before the grant. Once granted, the use is irrevocable until that step. Its completion is an independent effect that can be delayed for arbitrarily long. The scheduler cannot force, predict or trust an upper bound on that delay. There is no primitive that turns an occupied scope into nonconflicting historical evidence. There are no hidden cross-scope dependencies in the single-scope operations.

Compare two promises:

1. **Independent progress.** If only X is held indefinitely, an otherwise eligible new Y-only request is eventually admitted under continued service of the shared policy and of the independent Y path. The symmetric promise holds with X and Y exchanged. In particular, pending A cannot pin the free scope forever in either case.
2. **Joint progress from finite blockers.** A is eventually admitted in any continued-service history in which every already admitted or later admitted individual conflicting use finishes in finite time. These histories may contain indefinitely many later single-scope offers.

The promises are about the same protected owner profile. Neither assumes another eligible full-support request has priority over A. The comparison admits one initial X holder, followed by one offered single-scope request at a time on the free side.

## Adversarial continuation

Start with an X-only use admitted and not yet completed, Y free, and A queued. Submit an eligible Y-only request. Consider a continuation in which the X holder never finishes. By the first promise, there is a finite prefix of continued independent service in which the Y-only request is admitted before X completes. Until that admission, the same prefix can occur with an X holder that will finish later. Choose that prefix, postpone Y's completion, and then complete X.

At the resulting cut Y is occupied and X is free. Submit an X-only request. Again the indefinitely held Y extension requires a finite prefix admitting the X request before Y finishes. Follow that prefix and complete Y after X becomes occupied. Repeat these two steps.

Every individual holder finishes within a finite part of the resulting infinite history. The shared policy and available independent service continue. At all points while A is pending at least one scope is held by an incompatible use. A never has the required joint opportunity. Any reservation the policy makes in advance for A still has to yield in each indefinitely stalled comparison, since the first promise requires a successful single-scope admission. The second promise therefore fails. There is no unfair scheduling of a continuously available joint acquisition in this construction. The acquisition is never enabled.

This is a schedule-existence result under adversarial unbounded delay, rather than a deadline claim. For a nondeterministic policy promising both properties on all allowed schedules, choose a finite successful prefix of each stalled continuation. A probabilistic promise under a specified distribution of completion times is a different profile.

## Ways the model can differ

| Changed premise | What it permits |
| --- | --- |
| Finite interference, or a proven jointly free acquisition opportunity that the owner can consume | A joint request can make progress once that opportunity exists. Per-scope recurring availability is weaker. |
| Reserve available scopes for the joint request while other scopes retire | Later single-scope work can be blocked on a currently unused scope. This may be allowed by the profile, and can create joint availability under finite blockers and a suitable acquisition order. |
| Cancellable or revocable admissions with safe effect closure | An owner can obtain genuine release after revocation, if the actual effect cannot survive it or the obligation can be discharged independently. Posting a cancellation request supplies no such result. |
| Use immutable snapshots or accept a durable obligation without taking both live scopes | The operation can have a different support or acceptance contract. Check that the original promise did not require both actual effects at that decision. |

A globally fair scheduler alone is insufficient in the original model. It needs a fair **opportunity** at the actual acquisition boundary, or the profile must permit changing how opportunities become available. A scope's admission interface should therefore state whether independent service is required during an unknown stall and whether a cross-scope request needs eventual admission despite a continuing stream of finite blockers.

## Exact boundary for a fixed support family

Generalize to a fixed family of nonempty supports. Two request types conflict exactly when their supports intersect. Each admitted use holds its entire support until its terminal step. Assume requests remain valid while pending, permission and all support checks are mediated by the same admission interface, and every type can recur. Waiting requests have no irrevocable partial acquisitions. The independent-progress claim forbids a permanently held request from indefinitely preventing a disjoint request from entering when the latter has no other permanent incompatible holder. To state the finite-blocker claim per request, hold its own validity and execution premises fixed and require eventual admission when every granted incompatible use finishes in finite time. Each enqueue has only finitely many predecessors. Use continued fair service at the actual admission steps.

In this profile the two promises are jointly attainable for all requests exactly when the conflict graph is a disjoint union of cliques.

**Necessity.** If a target A has disjoint neighbors X and Y in the conflict graph, alternate requests of types X and Y as in the two-scope construction. Each intersects A, but a pending A cannot legitimately block new X indefinitely when only Y stalls, or vice versa. The two finite stalled-history prefixes can therefore be concatenated with delayed releases. A never has its whole support available. This is an induced path of length two in the conflict graph. Every connected graph that is not complete contains such a path: take the first three vertices on a shortest path between two nonadjacent vertices in that component.

**Sufficiency.** Service each clique independently with an age-ordered queue of complete offers. Reserve no scopes until the grant itself. A clique has at most one active request, and every type outside it is disjoint from all types inside it. When the current holder reaches its terminal step, grant in queue order under continued service. The non-bypass order cannot transmit a permanent stall to a disjoint request, because any older request blocking that request lies in its own clique. If all holders that conflict with a given pending request finish, its finitely many older clique requests cannot keep it pending forever. This construction preserves independent progress without a global order across cliques.

The criterion is a limitation on the conjunction of these particular progress promises. A system with crossing supports can still preserve exact safety and both positive finite runs separately. It can also retain a weaker progress promise such as eventual joint service after a finite interfering prefix, or allow revocation with actual closure. Restricting the trace family, admitting partial ownership with a changed effect contract, or introducing shared locks that make otherwise disjoint work dependent requires a separate comparison with the original promises.

## Mixing irrevocable and revocable admissions

Now permit some types to be revocable. Give the owner a qualified way to retire each of their granted uses in finite service, without cooperation from a lost executor, release of another held scope, or loss of any accepted effect. This is an assumption about actual guarded closure. A pending cancellation message or a terminal status at the scheduler alone supplies no such operation. Other admissions remain irrevocable.

In this stronger primitive profile, the exact obstruction is a target type with two **disjoint irrevocable** conflicting types. Necessity repeats the alternating-holder argument with this pair, so the available revocations never apply. For sufficiency, absence of such a pair means any pending target has at most one actually admitted irrevocable blocker, because simultaneous holders have disjoint supports.

Use the following protected service discipline. At each admission opportunity, choose the oldest complete request with no currently held irrevocable conflict. Protect that choice against new conflicting grants for a finite service segment. Retire the revocable holders still blocking it, using their guaranteed closure, then grant the chosen request. Leave temporary retirement activity under protected custody and apply fair service to this finite segment. Reassess pending requests at each segment end and each terminal release before new grants. Finite service segments do not create permanent shared blocking. In particular a pending request behind an indefinitely held irrevocable blocker does not reserve any of its other scopes while waiting.

For a target whose incompatible irrevocable holders all finish, wait for its possible one current blocker to finish. There is a service opportunity before another blocker can be granted; the target has no irrevocable conflict at that check. Choosing a different request on that opportunity can preempt the target only if the chosen request is older. There are finitely many such older requests, each can be granted once, and any that newly holds a conflicting irrevocable support must also finish under the premise. The target therefore eventually gets a finite grant segment. The same discipline admits work disjoint from an indefinitely held scope, subject to its own finite blockers. Thus a conflict graph with crossing supports can meet both promises when the right blockers have a qualified revocation operation.

The condition is weaker than making every holder revocable. For a given target, even one of the two alternating blocker types being revocable defeats that particular counterexample. Conversely the proof cannot count a holder as revocable when retirement may wait indefinitely for the very authority or resource the joint request is trying to gain. Such a late effect needs its own closure and progress proof.

**Cheapest falsifier.** Alternate two nonrevocable one-scope holders so the other admission always precedes each release. Require the policy to explain either a true joint opportunity or which independent admission it can legitimately defer. The positive control stops the stream, delivers all terminal releases, and serves A with both scopes.

**Assurance.** The impossibility and constructive policies are hand deductions from the two progress clauses and the stated effect semantics. The positive mixed case relies on the separately qualified retirement and admission service. No run or formal proof execution was used.
