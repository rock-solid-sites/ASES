---
title: When can private Work Unit contents survive holder loss?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Surviving-content-at-handover.md
  - docs/research/kernel-0/Custody-at-an-admission-closed-cut.md
  - docs/research/kernel-0/What-a-receipt-reveals.md
last_updated: 2026-11-28
---

# When can private Work Unit contents survive holder loss?

If the evidence that survives a permitted loss would also belong entirely to a forbidden observer, exact recovery and perfect concealment of the same contents conflict. Counting independent replicas can miss this conflict. A placement may need evidence from a designated reader authority as well as enough data holders, and the authority itself must be included in the declared loss and access model. [Recoverable content](Surviving-content-at-handover.md) · [Bound custody cut](Custody-at-an-admission-closed-cut.md)

## Exact condition for arbitrary fixed families

Fix one immutable confidential value from a finite set with at least two possible contents under the same authorized public facts. Model a finite set of holders whose views may contain correlated randomized shares. The full inputs available to recovery, including any necessary keys or private authority coordinators, must be represented. Let R be the family of nonempty sets of holders required to reconstruct the value. Let P be the family of observer coalitions whose complete available views must have the same distribution for every content.

Perfect secrecy and exact reconstruction, with unrestricted share size in this static model, are possible exactly when **no required recovery set is contained in a forbidden coalition**.

For necessity, suppose A is required to reconstruct and A⊆B for a forbidden B. The B-view determines the A-view by projection. Any exact recovery algorithm on A then distinguishes two secrets from B, contradicting privacy. This also holds for randomized zero-error recovery. One view possible under both secrets cannot be decoded to two different values.

For sufficiency, use the standard construction for monotone access structures. For every minimal required set A independently split the value into |A| pieces whose sum reconstructs it, over a finite abelian group. For example choose |A|−1 uniform independent masks and use the value minus their sum as the last share. Give each member of A its piece for that set. Every required coalition can read all pieces of at least one such split. A forbidden coalition misses a member of every A. In each split its partial pieces are uniform independently of the secret, since a missing coordinate can absorb the sum constraint. Conditional independence across splits preserves this property for its whole view. This construction can be expensive. It establishes feasibility for the access contract without forcing a particular representation or cost. An empty required set is impossible for a nonconstant value unless public facts already determine it. [Ito, Saito and Nishizeki, *Secret Sharing Scheme Realizing General Access Structure*](https://doi.org/10.1002/ecjc.4430720906)

## Exact threshold with known and undetected loss

Suppose there are n independent named holders. Any t holders may pool their share observations, any e may be known missing at recovery, and up to b others may replace delivered share blocks without detection. Assume finite share alphabets and that all placements of failures in that envelope can occur. Assume exact recovery of the same fixed content and no content-dependent side evidence helping either party. Then the sharp condition is

```
n > t + e + 2b.
```

For the lower bound, privacy gives a realizable share vector for each of two different values with the same observations on a fixed set of t holders. They differ in at most n−t coordinates. If n−t≤e+2b, remove up to e of those differences and split the rest into two groups of size at most b. Construct one received vector by using the first value's shares on one group and the second value's shares on the other. At most b surviving coordinates changed in either explanation. The same input would have to decode to different secrets. If the full holder set were forbidden, the access condition already rules out recovery.

For sufficiency, use an evaluation sharing scheme over a field with n distinct nonzero points, with the secret as constant term and t independent uniform coefficients of degrees 1 through t. Any t observations are uniform independent of that term. Different sharing polynomials can agree at at most t evaluation points. The full share vectors therefore have distance at least n−t, so any e erasures and b arbitrary replacements leave a unique possible polynomial when the inequality holds. This is the threshold sharing and error-correction argument. If every bad share is independently identified and discarded, its fault contributes an erasure rather than an unknown substitution. That reduction requires retained authenticity and fresh version binding. [Shamir, *How to Share a Secret*](https://doi.org/10.1145/359168.359176) · [Content distance argument](Surviving-content-at-handover.md)

## Meaning for Work Unit continuity

Reconstruction imports no new permission. A reader must still be entitled to the result of decoding, and membership/selection evidence must identify the final immutable cut. A manifest whose digest or metadata reveals content distinctions changes the forbidden view. Encrypted fragments whose complete decryption keys are available to the forbidden coalition count as available information. An authority service excluded from a failure envelope can change the theorem's result because it supplies extra evidence. Include any such premise explicitly.

**Disposition.** Define recovery and prohibited observer families on the same actual views, and check their inclusion conflicts before comparing placements. This result treats a single fixed placement and its retained data. Moving or revoking observers with old share copies requires a temporal disclosure model. It does not choose a production sharing mechanism or report a storage experiment.

## Mechanized obligations

The [Lean proof](proofs/PrivateCustody.lean) checks that common possible observations defeat exact recovery of two secrets and checks the threshold arithmetic for admissible reconstruction degrees. Run `lean docs/research/kernel-0/proofs/PrivateCustody.lean` on Lean 4.19.0. Both theorems checked. The general construction, probability argument and coding correspondence are deductive.
