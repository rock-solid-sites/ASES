---
title: Reading a current snapshot after owner separation
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Separating-a-live-continuing-owner.md
  - docs/research/kernel-0/substrate-reduction/Retained-snapshot-bindings-across-scopes.md
  - docs/research/kernel-0/Sampling-eligibility-at-separate-owners.md
last_updated: 2026-12-01
---

# Reading a current snapshot after owner separation

Independent write authority can coexist with a coherent current read of all owners. Point reads alone can certify a snapshot when they span a stable interval. With independently stopping writers and unrestricted interference, stored scan evidence can make the read wait-free. In the fixed-slot model below, one owner may write without participating in that evidence. Two such owners make the wait-free guarantee impossible. [Owner separation](Separating-a-live-continuing-owner.md) · [Retaining already bound snapshots](substrate-reduction/Retained-snapshot-bindings-across-scopes.md)

## Fixed-slot profile

Each owner is the single sequential writer of one slot, with an atomic read of its value and increasing, never-reused write revision. Include all changes within the required snapshot view in that publication sequence. A current scan must return the entire value vector from some actual cut during its invocation. It supplies no later permission to mutate at any owner. Assume finite membership, arbitrary writer interference, readable slots despite writer stoppage and atomic installation of whatever fields a slot publishes. A progressing operation gets finitely many own slot steps to complete under a wait-free promise. The data values themselves can repeat. Owner replacement must preserve revision nonconfusability and the declared availability of the slots if it is included in the profile.

Two collections giving the same stable revisions for every owner certify one current snapshot. Each slot was unchanged between its two samples, so the cut between the two passes supplies the result. A group of unchanged samples is a sufficient witness. Continuous writes by an adversary can defeat all such rounds. Comparing repeated values without the revision premise permits a transient intervening publication. [Bound snapshots of independently evolving owners](substrate-reduction/Retained-snapshot-bindings-across-scopes.md)

## Two owners publishing only local values

Suppose two owners A and B publish only their own values and local revisions. They can act independently of the reader and each other. Other owners may all stop before the scan with readable, unchanged slots, including any stored scans from before the invocation. Give each independent slot three permitted values. Use one common value and one distinct private value in each of two histories. At the beginning of the scan at least one slot holds its history's private value in each history. Begin with the same counts across the two histories. Before any reader sample, write the requested slot's common value after ensuring the other slot carries its private value. Use the same sequence of writer events, including revision increments, in both histories. Repeated samples of the same slot need no further write.

The reader gets identical local values, revisions and other slot observations in both histories. At every cut at least one slot holds its history's private value. That value never occurs in the other history, so the sets of full value vectors within the two scans are disjoint. Arbitrary initial private values can be reached before invocation by writes after the last common fixed stored view. If the scanner returns, its output cannot be valid in both histories. If it continues indefinitely despite taking steps, its wait-free promise fails. The same argument permits adaptive slot choices, with the histories extended according to the common trace. It excludes a guaranteed progress and correct snapshot combination in this point-only view. Availability of a protected earlier cut known to lie inside the invocation, or a protocol that alters what the independent writers observe and store, changes its premises.

The lower bound also holds for two local bits when every write toggles its bit and the revision is the exact toggle count. Use four histories, each excluding one different pair of bits during the scan. The other three pairs form a path with a center from which either coordinate can be toggled and toggled back. Before the jth unassisted sample, arrange that the slot being read has bit zero and revision 4j in every history. Choose the other bit to avoid that history's excluded pair, with revision 4j or 4j+1 according to its parity. Counts begin from a known zero initialization and can be made at most one before invocation in every history by choosing the starting pair there. Between successive samples, every count increases by at least three. In each history move from the previous allowed pair to the center and then to the chosen next pair. This costs at most two toggles per coordinate. The costs have the correct parities, so any remaining even count for either coordinate can be supplied by out-and-back excursions from the center. The same procedure reaches the first target from the starting pair. As a result all readers' point reports agree while for each possible bit pair one history excludes it throughout the scan. Leaving older stored scans unchanged cannot supply a common cut within the new invocation.

## One owner can remain independent of scan evidence

Use the classical writer-assisted snapshot construction with a separate pivot read for the one owner that publishes only local values. Each other owner stores a complete scan result beside its own value and revision in one atomic slot write. Before updating, that writer completes a scan, then publishes the local update and stored scan together. Its next update starts only after this publication. A stored scan can be represented by a bound immutable object if the same complete result remains retrievable. [Afek et al., *Atomic Snapshots of Shared Memory*](https://doi.org/10.1145/153724.153741)

For a scan, collect the assisting slots, read the unassisted slot once, then collect the assisting slots again. When all assisting revisions match, every assisting slot held its value at the pivot. The pivot is an exact sample of the unassisted slot regardless of its other writes. Without an unassisted slot, use any point between the passes. On a mismatch record which assisting writers moved during the round and repeat. If a writer moves in two different rounds, return the stored scan from its observed revision in the later round's second pass.

To justify that return, the writer's first observed movement proves a publication occurred after the scanning process started. Its later observed revision is strictly newer, since the rounds do not overlap and revisions increase. The stored scan of that later revision began after the writer's earlier publication and completed before the later slot write. Its own valid cut therefore lies inside the scanning process's interval. Induction by completion order proves valid cuts for every stored scan that is used. A scanner can rely on a stored result only after that result has already completed. After at most one more failed round than there are assisting owners, a writer must have moved twice. The scan is wait-free under the profile's readable atomic slots. The bound counts slot operations and does not imply an elapsed-time guarantee.

**Disposition.** A coherent joint observation does not force one owner to serialize all the writes in this profile. Wait-free snapshots under unrestricted changes can be shifted into the scope of what writers observe and retain. One unassisted writer can preserve a fully local update path. If another writer must make progress without that cooperation as well, the point-read model cannot also guarantee wait-free scans. A guarded authoritative change after the scan still needs its own currentness and mediation proof.

**Basis and cheapest falsifier.** The construction specializes the cited snapshot method. The two-history separation is a hand argument for the fixed local-slot contract. Offset both assisting and unassisted movement inside a scan and check that a returned helped result was produced during that scan. For a point-only candidate, alternate the sampled owner while leaving the other value unobserved, keeping per-owner revisions identical across two histories. The assumption that slots always remain readable is essential. No implementation or experiment was run.
