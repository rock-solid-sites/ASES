---
title: When can ORDER complete a fence without the outgoing execution?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
last_updated: 2026-12-14
---

# When can ORDER complete a fence without the outgoing execution?

**Decision.** For selective Work Unit replacement, require an enforceable boundary between old and new authority at each affected effect. If replacement must complete without the outgoing execution's cooperation, also require a protected way to reach that boundary. These duties can share one owner transition. An acyclic order on completed events alone establishes neither. No separate scheduler, clock, global counter or barrier instruction follows from this example.

This note tests a consumer guarantee. It leaves the [neutral Kernel-0 requirements](Kernel-0-Evidence-Packet.md) unchanged. The stronger progress condition below is an explicit option, not an inferred baseline requirement.

## 1. What is being minimized?

Use ISOLATE to describe the protected work and resources, CONNECT to describe who can propose which effects, and ORDER to describe the permitted change of that authority relative to actual effects. The names allocate proof obligations. A single physical operation can discharge several. Count the assumptions behind it.

Fix position P, outgoing tenure X, eligible successor Y and independent position Q. Fix the protected effect, for example a new committed append. The scope of a fence is the set of effects whose authorization depended on X at P. Consider a valid, uncontested replacement with stable management authority. Require a positive control for X before replacement and for Y afterward, with other guards enabled. Preserve Q's independent eligibility. Erasing the work, permanently denying everyone or dropping an outstanding obligation is inadmissible.

| Promise | Required evidence | Insufficient substitute |
|---|---|---|
| Historical order | A legal explanation for actual accepted effects and their attributed replies | A sorted list of requests |
| Protected fence | At a definite cut, preserve earlier commitments and exclude every still-possible fresh X effect in scope, including delayed offers and declared recovery paths | A version assigned at intake or a legal history chosen only after later events |
| Unilateral completion | The trusted side can establish and report the fence under specified service assumptions even if X takes no further step | Absence of an explicit acknowledgement field |

A delayed reply describing a committed append can remain legitimate. A valid old request still awaiting admission has no such privilege. If a separate device or service can act after owner acceptance, define whether the promise governs authorization or the external effect itself. The latter requires closure at that later boundary. A settled owner ledger alone cannot impose it.

## 2. Reuse and extension

[Which gates must fence?](Which-gates-must-fence.md) tests whether any remaining path from a supplied residual state can reach an old effect after the proposed fence. [Custody at a closed cut](Custody-at-an-admission-closed-cut.md) requires accepted work to survive that same cut. [Fixed handover order](When-handover-order-must-be-fixed.md) distinguishes a protected decision from retrospective explanation. [Recovery progress](When-recovery-must-make-progress.md) and [shared scheduling](Composing-owner-progress-under-shared-scheduling.md) treat infinite waiting separately from safety. [Fixed-owner coordination](Coordination-in-the-fixed-owner.md) assumes a supplied predecessor and asks which fresh successes fit together.

The additional question is constructive. Starting **before** a fence, can a trusted controller force a safe, completed replacement using only its available actions and observations? A safe destination may exist while every path to it requires the old worker to move.

## 3. Exact finite test under explicit assumptions

Model a finite set of possible configurations, including pending permits, selected authority, retained content, queued replies, control flow and recovery possibilities. Include any history needed to check preservation and attribution. A controller's information state B is the nonempty set of configurations consistent with its protected observations and its own previous actions. A singleton suffices with complete observation.

Use discrete opportunities for the trusted controller to act. Between opportunities permit any interference in the chosen contract, including X stopping permanently. Assume continued trusted service only where it is actually available. A step that may block forever on X must include a losing outcome ⊥. Model equivalent starvation before the first opportunity too. A silent interval that cannot affect the claim can be hidden. No fairness for X, wall-clock deadline or infinite sequence of host failures is assumed. This finite test does not encode additional fairness constraints unless separately modeled.

Choose the goal G to contain exactly those information states in which the controller knows replacement has completed successfully and can report it to an available management caller. In every possible configuration, the new authority is selected, the protected cut is fixed, the old-effect residual test passes, required earlier work survives and unaffected authority is preserved. Include any promised durable outcomes. A management reply still blocked behind X is outside G. An unsafe intermediate observation is a losing outcome even if a later repair is possible.

For a common authorized action a at B, let Next(B,a) be all possible next information states, split by subsequent trusted observation. Include ⊥ for a possible failure of safety or permanent loss of required service. Never allow ⊥ into G or give it a winning action.

    W₀ = G
    Wᵢ₊₁ = Wᵢ ∪ { B | some common authorized a has
                       nonempty Next(B,a) entirely within Wᵢ }

Stop when the set stops growing. Count cost in trusted decision opportunities, not elapsed time.

**Claim.** Membership in the final set is necessary and sufficient for a strategy guaranteeing safe unilateral completion in this finite model.

**Proof.** At a newly included state, choose a witnessing action. Every permitted response strictly lowers the first inclusion index, so completion follows without assistance from X. Conversely, outside the fixed point every available action has a losing outcome or a possible successor outside the set. A state with no action is stuck. With exact information updates, successive adversarial choices give compatible finite prefixes. In a finite, finitely branching model an infinite sequence of such prefixes has a consistent infinite execution. Hence the controller cannot guarantee completion. The least inclusion index gives the smallest worst-case bound in these rounds. Overapproximating uncertainty preserves the sufficient direction only.

The quantifier order matters. A different safe action for each hidden configuration does not give the controller one action it can choose. For example, if exactly one of two gates holds a live permit, and fencing the wrong gate disables an unrelated position, the controller needs a discriminating observation or a safe common action. If fencing both is harmless and possible, that counterexample disappears.

## 4. Small separating histories

| Starting condition after a management request | Trusted options | Result |
|---|---|---|
| X has no pending effect and is asleep | Select Y and report, without consulting X | Winning in one round if that is one guaranteed action |
| X has queued an old offer. Every commitment still crosses the current route check | Select Y at the same protected decision boundary and report | Winning in one round. The queued bytes can remain |
| A downstream permit bypasses route selection. Only X can surrender it | Wait or select immediately | Waiting can last forever. Selection can leave a stale effect possible. Losing |
| Same permit, with trusted invalidation that also prevents reissue, followed by selection and report | Invalidate, then select and report | Winning in at most two rounds if each action has the stated service and the old cut preserves prior commitments |
| No outstanding old effect. The trusted controller is blocked delivering a prior reply to X | Only X can unblock delivery | The effect test passes, but reporting replacement is unreachable |

These are semantic controls. The two-round example does not imply a need for two primitive instructions. A sink with an indivisible selection and invalidation operation can collapse the rounds.

## 5. Apply the distinction to the guarded owner

The [W1–W6 record](Guarded-owner-integrated-acceptance.md) supplies positive and negative replacement histories under fixed routes and a qualified database. The [owner](guarded-owner/owner.py) binds origin to a channel and processes selection and fresh mutation through the same writer. A queued old offer still faces the current route at decision. A retained-key lookup can report a prior result. These facts support a combined local decision boundary. They do not prove the stronger service promise.

**Conditional source finding.** In [the serving loop at the inspected revision](https://github.com/rock-solid-sites/ASES/blob/7e6e9616874603b2f86dbb0ea3b2369df60e4731/docs/research/kernel-0/guarded-owner/owner.py#L166-L192), the same thread calls apply and then sendall before processing another ready channel. The [worker control path](https://github.com/rock-solid-sites/ASES/blob/7e6e9616874603b2f86dbb0ea3b2369df60e4731/docs/research/kernel-0/guarded-owner/worker.py#L72-L81) separates sending from receiving. If the permitted environment can leave a worker endpoint open with no room to accept a reply and no future drain, a blocking reply can strand the manager outside the goal. A worker that merely stops with one small reply and sufficient buffer space does not establish this history. Neither does a closed peer that produces a handled error.

The key distinction is between a worker stopping **with a live effect permit** and stopping **with only a reply outstanding**. Only the former necessarily raises an old-effect question. Both can raise a service question. No claim is made that the frozen test driver permits buffer exhaustion or that a blocked run was observed.

**Cheapest discriminator before any implementation change.** Establish the actual bound on unread responses per route under the chosen caller contract, response sizes, guaranteed delivery capacity and who can restore management service. A supported bound that ensures every required send completes excludes this particular path. Alternatively show that management can proceed independently of reply delivery while preserving accepted outcomes and the promised retry interface. A client-side timeout alone establishes neither. Changing delivery must not allow an old accepted effect to be issued again as fresh.

## 6. Consequence for primitive count

For the local safety profile, protected selection can itself be the fence. Work left in queues need not be enumerated when every remaining path must revalidate at commitment. For unilateral progress, one must additionally show that the trusted side can force the protected cut and report it. Requiring the outgoing worker's cooperation, even indirectly through delivery, would move that authority back to the worker.

This is a distinction between two obligations of ORDER. It is not evidence that a fourth primitive is necessary, or a proof that the triad suffices for arbitrary execution budgets, physical deadlines, external cancellation or cross-owner recovery.

**Status.** Source inspection and paper argument only. No runtime trial, proof replay, historical specification adoption or change to the guarded implementation.
