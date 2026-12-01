---
title: When compensation can erase a pending effect
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Cancelling-a-compound-obligation.md
  - docs/research/kernel-0/Which-decisions-can-ignore-an-unsettled-effect.md
  - docs/research/kernel-0/Removing-order-between-work-unit-effects.md
last_updated: 2026-12-01
---

# When compensation can erase a pending effect

An inverse can recover a final value without preserving the history promised by cancellation. If work admitted in the meantime could observe the cancelled effect, its response or actual consequence can expose the difference even after the values are restored. When the intervening effects are affine, the exact compensation can be maintained as one transformed difference without retaining the entire order. [Whole cancellation of irreversible parts](Cancelling-a-compound-obligation.md) · [Unresolved differences under fresh work](Which-decisions-can-ignore-an-unsettled-effect.md)

## A distinct cancellation contract

Fix an authorized tentative change T under an owner that can also perform an authorized compensating effect. An accepted cancellation promises that the protected state and intervening substantive trace match one where T never affected them. A tentative status observation or annotated compensation receipt can be allowed as a separate administrative observation. An independently observable irreversible application of T cannot count as erased under a profile that includes that observation. The bounded construction below excludes such a direct observation and treats every required attributed outcome of intervening work as part of the substantive trace.

Compare an actual history running T and then an intervening sequence of captured requests to an erased history running the same captured requests with the same qualified external inputs from the same predecessor, with no T. Assume a deterministic decision relation on these inputs. For each intervening request the erased history must permit the actual transition and its observed attribution. A different refusal, result, externally visible consequence or decision identity is already a witness against erasure. If every required observation agrees, restoring the erased state at cancellation suffices for all subsequent behavior from that state, assuming the same surviving protected rights and obligations. A previously proved equivalence for all future observations can also justify restoring a representative. This checks the entire trace that the contract exposes. It is separate from a contract admitting an explicit, historically visible compensating action after an ordinary effect.

## Maintain the displaced contribution

Consider x∈Fⁿ over a finite field. T tentatively adds a fixed vector d. The intervening accepted requests apply given affine maps `x ↦ Bⱼx + bⱼ`. Guard inputs, replies and any emitted effect descriptors included in the reference must also match between the two histories. Let d₀=d and dⱼ=Bⱼdⱼ₋₁. Under the same intervening decisions the state difference after j steps is exactly dⱼ, since the offsets cancel.

If request j exposes an exact affine observation with linear part Cⱼ of its predecessor, its value agrees exactly when `Cⱼ dⱼ₋₁=0`. If its guard evaluates a predicate, check the actual truth of that predicate in both views. A guard demanded only on the accepted histories in this profile must still be legal in the erased history. Where some intervening operations may produce different effects between the views, there is no license to replace them by one common affine map in this analysis.

After m agreeing intervening steps, the final correcting translation is `−dₘ`. A blind use of `−d` restores the exact state only when dₘ=d. Maintaining the current displacement with the same protected transitions avoids retaining the whole order for this correction. The owner must bind the retained difference to the exact tentative identity, keep it coherent with each protected update, and atomically settle the cancellation with the corrective effect. Repeated cancellation cannot apply the same correction again. Availability and cost of the selected actual effect boundary are separate.

With a tentative increment on the first coordinate followed by an allowed swap, the displacement at cancellation is in the second coordinate. Subtracting the original first-coordinate increment would change the wrong value. If the swap also returned that earlier first coordinate, its reply could already distinguish the erased history. Subtracting the second-coordinate displacement would then recover the correct final state while leaving the trace mismatch unrepaired. If instead the product of the intervening maps sends d to zero, no data correction remains. Earlier observations and the terminal disposition still have to match.

## When the difference itself must survive

Suppose recovery has only the current protected view, unresolved tentative identity and identical other observations in a set of histories. If their required erased states differ, some surviving evidence must distinguish those histories before exact erasure can succeed. In this affine profile the exact requirement is to distinguish their reachable current displacements. Once dₘ and the actual x are known, the erased view is x−dₘ. With q distinct displacements compatible with one current view, at least q distinguishable trusted evidence configurations are necessary for exact restoration. This bound is conditional on the common-view reachability. It does not claim that all possible products of linear maps accompany the same current data.

For example, over a two-coordinate bit field, allow either an identity or swap between the tentative increment and recovery with no attributed value in the intervening reply. Choose different old images so the final actual image is the same. If the chosen transform and old image can both be forgotten, one history still needs a first-coordinate correction and the other a second-coordinate correction. A trusted retained displacement, a complete surviving transform history, or an allowed rule forbidding one of the histories can remove the ambiguity.

**Disposition.** Compensation can provide an explicitly chosen state-and-trace restoration profile for a reversible protected change. It requires noninterference of the intervening observations and evidence for the current correction. A terminal success reporting that no irreversible part ever applied still requires the actual effect-side history proof. [Moving a pending part between owners](Moving-unsettled-delivery-between-effect-owners.md)

**Basis and cheapest falsifier.** These are hand deductions under deterministic captured inputs, the chosen erased-trace contract, and actual guarded access to the correcting mutation. Use a tentative first-coordinate increment, a protected swap and a cancellation. One check compares the correct restored coordinates. Another gives the swap a reply exposing the changed coordinate, creating an irreversible observation that final repair cannot erase. No qualifier for application-side compensation or proof execution was run.
