---
title: Recovery evidence before an in-place install
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
  - docs/research/kernel-0/substrate-reduction/Guarded-acceptance-and-its-observation-boundary.md
  - docs/research/kernel-0/Recovery-with-several-legal-outcomes.md
last_updated: 2026-12-01
---

# Recovery evidence before an in-place install

If an interrupted, unpublished installation must restore its predecessor, current bytes and install progress can leave different old values indistinguishable. The exact recovery information depends on when the owner has to choose what to save. A code frozen before several possible interruption cuts can need more states than the largest ambiguity at any one cut.

## Decision and model

The [in-place holder proof](Event-driven-boundary.md) protects readers during a partial install and assumes a surviving holder. A later recovery profile might add loss of the owner during that hidden interval. This study compares exact rollback of an unpublished install with retaining an immutable predecessor. The [Evidence Packet](../Kernel-0-Evidence-Packet.md) does not choose between rollback before acceptance and continuation of an already accepted obligation. Here the reference requires exact rollback before acceptance. After acceptance it requires the accepted successor. A trusted surviving cut tells recovery which case applies. Unfenced old writes cannot be allowed to act through recovery.

Fix one operation plan and a finite family of possible old authoritative images `X`. At a permitted interruption before publication, let `z` be all trusted surviving observations other than the new evidence being counted. Include the partially overwritten image, selected request, any surviving progress information and any other data an admissible recovery can consult. For each possible `z`, let `F(z)` contain the old images that can leave precisely that observation. Assume no other observation can distinguish those cases during recovery, and that the recovery service must produce the exact old image.

If the owner can bind an extra code to a particular `z` before that cut can become externally recoverable, a code of size `|F(z)|` is necessary and sufficient at the cut. Distinct images in that set have different required recovered values. A rank within the set decodes the exact predecessor. This is an information bound. To realize a moving code, the owner still owes a crash-consistent update of code, data and any progress or publication marker it uses.

## One code chosen before the cut

Now require that the extra evidence is a fixed function `c(x)` of the predecessor, chosen before the install can take any of its permitted paths and left unchanged until publication. Build a graph on `X`. Link `x` and `y` when they are distinct and can both produce the same surviving observation `z` at permitted cuts.

**Necessity.** Endpoints of an edge cannot have the same code. They would give equal trusted inputs `(z,c)` and require different exact restorations. This holds even if the cuts are on different install paths.

**Sufficiency.** If the code colors the graph, each `F(z)` has distinct codes for all its members. Under the declared plan, a legitimate `(z,c)` has exactly one matching predecessor. Decode it while access stays closed. Recover the predecessor, and reopen only after the recovery's own logical effects finish and old install attempts are terminal or fenced. The reconstruction does not decide whether a published result already occurred. That is settled by the trusted publication cut premise.

The optimum frozen alphabet is the chromatic number. This specializes the [earlier recovery coloring criterion](../Recovery-with-several-legal-outcomes.md) to a new constraint: the same code must work across all allowed interruption paths, while recovery sees the actual surviving fields and progress at each cut. The worst single-cut ambiguity is a lower bound. It need not be the optimum across cuts.

## An exact separating family

Let the old image have `n≥3` binary cells, exactly one equal to one. The operation installs all zeros. Before publication the owner may overwrite any subset `E` of at most `k` cells, with `2≤k<n`. Recovery observes the surviving cells and the exact overwritten set. A permitted execution can do its last part under a logical primitive that leaves no additional recoverable unpublished cut beyond that envelope. Alternatively, read this as a bound for the stipulated subset of cuts.

If the one is still visible, the old image is known. If it was erased, the potential old images are the one-hot images with their one inside `E`. The largest ambiguity has size `k`. A plan that knows and fixes the relevant erasure scope before choosing the code can save a value from an alphabet of size `k` for that plan's cuts. If every allowed erasure set remains possible after one code is chosen, any two original positions can be erased together. The conflict graph is complete and `n` codes are necessary. Saving the original position suffices. For `n=3,k=2`, each reported cut leaves at most two candidates, yet two fixed codes fail.

If permitted cuts are a fixed nested sequence of destructive overwrites, with no other observations that recover lost values, the ambiguity partitions can only coarsen. The last partition then contains each earlier ambiguity. One code can use distinct indices within each last-cut block and reuse indices across blocks. The largest last-cut block is sufficient. Thus the gap in the one-hot example depends on alternatives between cuts and does not justify extra evidence in every serial write plan.

## Implication for publication

Keeping an immutable predecessor is one way to meet the exact restoration promise. A protected in-place install can instead keep enough recovery information, restrict its write plan, or use a recoverable primitive for the relevant batch. An authorized continuation profile that completes the pending install may need different evidence. It must still distinguish unpublished and published occurrences wherever that distinction changes an old reply or the next allowed effect. Keeping only the new bytes cannot prove either decision.

**Cheapest falsifier.** Fix the candidate's frozen code and choose any two original one positions that share it. Overwrite those two positions, hold all other surviving observations equal, and ask recovery for the exact predecessor. The positive control restores either value with code and cut held coherently before reopening. If the plan rules out that erasure together, use a reachable edge in its own graph or retain that plan restriction in the proof.

**Assurance.** The bounds and decoder are hand deductions conditional on a complete cut model and trusted recovery inputs. They establish neither real owner-loss correspondence nor the cost of updating or persisting evidence. No experiment, checker or remote proof ran.
