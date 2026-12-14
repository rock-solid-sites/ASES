---
title: Choosing a closed recovery plan
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Reconstructing-a-cut-from-prepared-updates.md
  - docs/research/kernel-0/Recovering-an-external-effect-without-an-outcome.md
  - docs/research/kernel-0/Which-gates-must-fence.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Recovery-evidence-before-an-in-place-install.md
  - docs/research/kernel-0/substrate-reduction/Retained-snapshot-bindings-across-scopes.md
last_updated: 2026-12-01
---

# Choosing a closed recovery plan

When recovery is authorized to choose which optional work to finish, a dependency-closed plan can sometimes be decided without recovering the actual old schedule. The minimal and maximal legal plan bracket every such choice. Additive preferences admit a cut certificate. These results apply to choosing future authoritative actions under a stated recovery policy. They cannot settle what already happened.

## Decision and profile

[Prepared-cut reconstruction](Reconstructing-a-cut-from-prepared-updates.md) counts histories when the task is to identify which updates had already committed. The question here is different: a recovery profile explicitly permits completion of some prepared actions and cancellation of others, while preserving every protected accepted obligation. This could remove a requirement to reconstruct a particular unaccepted path. The scope of allowed cancellation and the evidence of accepted obligations are supplied by the reference.

Fix a finite partial order P of identifiable actions or results that the recovered owner could select as a common plan. A selected item requires every predecessor. Let K be a trusted set of effects or obligations that the contract requires to be carried forward. Let U contain every item available and authorized to carry forward in this recovery option. A plan must be an ideal I of P with `K⊆I⊆U`. The profile assumes closure is the only remaining joint compatibility condition. In particular candidate selection does not by itself perform any effect. Where later completion is promised, require qualified execution paths for the selected plan and closure of the omitted paths. No ambiguous old actual outcome is silently reclassified as optional.

## Feasibility and bounds

Let `L=↓K` contain K and every predecessor of K. Let `H=P \ ↑(P\U)` remove every unavailable item and everything that depends on one. Both L and H are ideals. Any legal plan contains L and lies within H. If `L⊆U` then L is itself feasible and is contained in H. If the inclusion fails, one mandatory item with an unavailable predecessor is a short witness of infeasibility. This proves the exact criterion.

Every ideal between L and H is a legal plan in the stipulated profile. There is no need to reconstruct how an old scheduler ordered unrelated available items. After selection, a topological execution of the chosen plan can establish actual completion if all action guards and progress premises hold under that plan. A declaration that a plan is closed does not prove that those operations are still independently runnable.

For a preference that improves whenever an allowed item is added, H is optimal. When each extra retained item has only cost, L is optimal. These are different policies. For example, keeping a prepared predecessor can be necessary to preserve a previously accepted result, and resuming a permitted but unaccepted descendant can be optional.

## Additive trade-offs

Let each item v have a finite signed weight `w(v)`, the declared utility of keeping it in the recovery plan. For the case of integer or rational weights and explicit P, construct a directed cut network. Use a source arc of capacity w(v) for each positive weight, and a sink arc of capacity −w(v) for each negative weight. Add a dependency arc v→p for each required predecessor relation, with capacity M greater than the sum of absolute weights. Force K to the source side and all outside U to the sink side with capacity-M arcs of the appropriate direction.

A feasible ideal gives a cut of capacity at most the sum of absolute weights, so a minimum cut never crosses a capacity-M arc when feasibility holds. Its selected vertices therefore form a feasible ideal. The finite part of the cut cost is the total of positive weights outside the selected set plus absolute negative weights inside. Minimizing that value is equivalent to maximizing the selected weight. An untrusted planner could supply the result. A checker can validate closure and mandatory membership, and if optimality matters verify matching cut and feasible flow values. The calculation neither authorizes cancellation nor makes those weights part of Kernel-0. It only selects among a declared feasible policy region.

## Where this abstraction fails

- Two actions can each be available and dependency-closed yet compete for a capacity allowing only one. This violates the assumption that closure is the only joint constraint. Taking H or using the cut construction in that larger model can choose both.
- Identical surviving evidence can leave an external effect actually accepted in one history and not in another. If the reference promises the original outcome, selecting an ideal convenient for recovery does not distinguish those histories. The [external outcome argument](Recovering-an-external-effect-without-an-outcome.md) still applies.
- A mandatory record that survives without its required immutable input or fence has an unavailable predecessor. Rebuilding the label or omitting the dependency from the graph does not restore feasibility.

**Cheapest falsifier.** Hold mandatory accepts and exact historical responses fixed. Remove one input or authority needed by their transitive dependencies and require the plan to refuse the unsupported continuation. In the positive case place a separate optional branch outside those dependencies and show an authorized plan can cancel that branch while preserving the mandatory results.

**Assurance.** The ideal and cut arguments are hand deductions. An actual application still needs exact dependency evidence, effect binding, allowed recovery semantics and qualified continuation. No optimization run, native trial or remote proof was executed.
