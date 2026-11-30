---
title: Retained snapshot bindings across scopes
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Retained-prefix-snapshot-bindings.md
  - docs/research/kernel-0/Checking-coherent-cuts-across-independent-positions.md
  - docs/research/kernel-0/Reconstructing-a-cut-from-prepared-updates.md
last_updated: 2026-12-01
---

# Retained snapshot bindings across scopes

Individually legal snapshots need not be coexistent observations of one history. The exact binding count for pending named captures depends both on the allowed effect orders and on whether the readers share a single current history. A common history can rule out otherwise possible combinations without eliminating the need to bind each returned cut.

## Decision and model

The [ordered-prefix result](Retained-prefix-snapshot-bindings.md) counts delayed read bindings when one append sequence supplies every past value. This study asks how much binding information remains when that sequence is replaced by several partially ordered streams, and whether their coherent captures require a retained global write log. Earlier [coherent-cut checking](../Checking-coherent-cuts-across-independent-positions.md) tests whether supplied intervals can share an installation order. Here the target is the number of distinguishable pending exact outputs, with final contents and known order held fixed.

Let `P` be a finite partial order of individually identifiable effects. The trusted final evidence identifies all of them and their order constraints, and allows reconstruction of the observable result of any prefix-closed set. A prefix-closed set is an order ideal, containing each predecessor of every effect it contains. Distinct ideals have distinct required snapshot outputs. For example, independent append-only owner logs expose their per-owner prefix lengths and bytes. If the interface quotients different ideals into the same output, count distinct output tuples instead.

Assume every linear extension of `P` is a legal reference history, and requirement `Q` fixes a partial order on a known set of `m` pending named captures. The captures may interleave with effects anywhere consistent with these orders. A single execution supplies one total event history for these observations. On later delivery the same name must return its exact bound snapshot. The set of pending names, final effects, and trusted constraints are all held fixed in the information bound. Evidence exported to surviving consumers counts if recovery can consult it.

## Coexistence and information

Assign to each capture r its proposed ideal `I(r)`. This assignment can be realized precisely when:

1. Its image is a chain by containment. Any two proposed ideals are comparable.
2. A required capture order `r < s` implies `I(r) ⊆ I(s)`.

**Necessity.** Two prefixes of a single total event history are nested. Required capture order fixes which prefix comes first.

**Sufficiency.** Sort the distinct ideals as `I₁ ⊂ … ⊂ Iₖ`. Execute effects first in `I₁), then in each difference `Iⱼ − Iⱼ₋₁), then the rest. Use a linear extension within each block. Ideal closure excludes a predecessor from a later block. Interleave captures at their assigned block boundaries, in a linear extension of `Q` within each group. No required capture edge runs from a later block to an earlier one. This constructs a legal common history.

Each different assignment changes the future answer for at least one fixed name. Thus if the disclosures above are given side information, the exact binding alphabet is the number of these assignments. Store a rank of the assignment in a fixed enumeration and decode it at query for an information upper bound. No retained total order among effects between those captured boundaries is necessary to reconstruct these named snapshots under the stipulated effect semantics. If other queries ask for that order, it must be counted.

## Exact examples

Let `Aₖ` count strict chains of `k` ideals. For each selected chain the capture map onto its k ordered elements must preserve `Q` and use every element. This gives the following counts:

| Capture-order evidence | Number of bindings for `m≥1` |
| --- | --- |
| All capture order known | `Σₖ Aₖ · binom(m−1,k−1)`, since the known capture list splits into k nonempty consecutive groups. |
| No capture order known and any common interleaving allowed | `Σₖ Aₖ · k! · S(m,k)`, where `S(m,k)` counts partitions of m names into k nonempty unlabeled groups. Assign the groups bijectively to the selected chain's levels. |
| Known order and independent owner chains with `Nᵢ` effects each | `∏ᵢ binom(Nᵢ+m,m)`. Each coordinate is its owner's nondecreasing prefix length across the common capture order. |

For two unordered names and k mutually independent single effects, each individual ideal is a subset. Ordered pairs with `I₁⊆I₂` number `3^k`: an effect is in neither, the second only, or both. Reverse the coordinates and subtract the equal pairs counted twice. The exact binding alphabet is `2·3^k − 2^k`, below the `4^k` pairs of independently selected subsets for k≥2. With two effects it is 14 rather than 16.

## What the bound changes

One protected global snapshot cut imposes real constraints even when no owner writes a shared order log. A publication design may preserve those constraints with a trusted binding to the actual acquired cut. A vector assembled from independently valid old owner values does not manufacture that binding. In particular, with two independent effects x and y, snapshots `{x}` and `{y}` are each locally admissible. Both cannot be current snapshots in a common execution of the two effects. A service that intentionally offers separately scoped observations can use a weaker contract and count a larger set of combinations.

**Cheapest falsifier.** Seek two incomparable proposed current snapshots with the same final effects, such as `{x}` and `{y}`. Let the consumer order be unknown to the recorder. If the service claims both come from one current history and can produce that tuple, the claim fails even before any exact-retention or layout question. A positive history captures `{x}` and then `{x,y}`, extends or preserves the final state, and later returns both exact values.

**Assurance.** These are hand deductions for finite exact observations with known feasible orders and a trusted reconstruction basis. They do not prove how to obtain a coherent cut, minimize an online encoder, preserve noncommuting effect semantics under reordered histories, or recover the final basis itself. No experiments or formal proof execution ran.
