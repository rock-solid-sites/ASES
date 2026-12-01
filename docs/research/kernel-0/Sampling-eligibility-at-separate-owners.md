---
title: Sampling eligibility at separate owners
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-owner-evidence-proves-a-common-cut.md
  - docs/research/kernel-0/Finding-a-common-cut-through-renewals.md
  - docs/research/kernel-0/When-a-lease-can-replace-a-fence.md
last_updated: 2026-12-01
---

# Sampling eligibility at separate owners

With only ordered point attestations, a collector can prove that independently changing owners were eligible together in the past. For n owners, the exact successful sample count in the stable case is 2n−1 under a continuous-incarnation contract. Prospective authorization at the actual effect needs coverage through that effect. [Common cuts from event order](When-owner-evidence-proves-a-common-cut.md) · [Owner renewals](Finding-a-common-cut-through-renewals.md)

## What one point attestation proves

Fix n independently changing owners for one exact proposed request. Each sample is a qualified observation at one actual owner event. Their strict order must be grounded, for example by awaiting an authenticated bound observation before requesting the next. Receipt arrival order alone does not establish the sample order. A positive observation binds the actual eligible incarnation, request and relevant effect dependency. Each eligible incarnation occupies one contiguous interval and its identifier is never reused at that owner within the observation horizon. A sample does not promise any future eligibility. There are no bounds on incidence or duration of renewals and no additional evidence relating actual interval endpoints between owners. The allowed histories admit arbitrary unobserved changes in the gaps and independent histories for different owners.

All positive samples bearing the same incarnation at an owner force eligibility throughout their closed span from first to last sample. Different incarnations force separate spans. A singleton positive sample contributes just its own point. Consider each owner's union of those observed spans. A joint eligibility cut is guaranteed by these measurements iff those unions have a common point. A common point belongs to one forced span per owner, hence is true in every consistent history.

For necessity, if the unions have no common point, interpret the ordered sample events at distinct integer positions and choose true intervals within an arbitrarily small expansion of their forced spans. Around each singleton use a correspondingly short interval. Valid repeated observations of an incarnation have no contradictory intervening observation at that owner. Distinct spans at one owner can stay separated, and all negative observations there stay negative. Choose the expansion less than half one time unit. Every choice of one forced span per owner with empty intersection remains disjoint as a group, since its latest start exceeds its earliest end by at least one unit. The expanded construction therefore has no all-eligible point while reproducing the same sample observations. A sample-free owner can stay ineligible throughout. Integer coordinates here only construct a compatible ordering. The collector needs no real clock. This necessity uses the absence of extra history constraints. [Checking all orders with known renewal events](Finding-a-common-cut-through-renewals.md)

## Sharp retrospective sample count

For n≥1, take one sample of each of the first n−1 owners, then a pivot sample of the last owner, then a second sample of each of the first n−1. Require positive evidence at the pivot and the same qualified positive incarnation for each bracketing pair. Their forced spans contain the pivot. The successful run uses 2n−1 samples. It can finish when a qualified stable interval allows all of those samples to complete. The proof makes no bound on how many rounds can fail during continuous interference.

Any successful certificate in this point-only model must cover a common point with the forced spans. At most one owner can contribute a singleton containing that point because sample events are distinct. Every other owner needs at least two positive samples in a matching continuous incarnation. Consequently fewer than 2n−1 samples cannot guarantee joint eligibility for n owners in this model, even if chosen adaptively. A qualified simultaneous sample of multiple owners or extra causal endpoint bounds change the information available. If the entire report is just a Boolean that may become false and then true between any two samples, n≥2 separate owners can instead have disjoint short live intervals around every positive sample. A finite record of such point Booleans alone cannot give this certificate.

## Prospective use at the effect

The second observations in the bracketing construction occur after the certified pivot. They can justify a later historical statement. They do not let a mutating operation at that pivot use evidence it had yet to acquire. Committing later, after both samples, can race revocation after the last evidence from any owner. Under the point-only contract one can append an otherwise invisible eligibility loss before a separate effect and retain the same samples. The operation needs a concurrent check at its actual boundary or some positive evidence that remains valid until that boundary.

In a different profile a trusted owner can install a hold that preserves the precise eligibility needed for the proposed effect until a bound release or settlement. If all the relevant holds are jointly obtainable and stay valid through the actual effect, one qualified receipt per owner suffices to establish that coverage. With independent prerequisites and no other source, omitting one owner leaves its eligibility unproved. A hold must be an authorized commitment at the actual owner, and a contract promising an immediately effective competing revocation would have to account for it. Acquiring and releasing the holds without harming progress is a separate obligation. [Independent progress and joint acquisition](substrate-reduction/Independent-progress-and-joint-acquisition.md)

**Disposition.** Retrospective audit can use bracketing evidence for one actual pivot without a shared clock. An authoritative prospective decision needs coverage at its own effect cut. A later valid observation, or a common point at another event, cannot stand in for that coverage.

**Basis and cheapest falsifier.** These are hand deductions about ordered attestations with recoverable, non-reused incarnation meaning and unrestricted independent gaps. For a candidate that accepts repeated Boolean samples, insert a withdrawal followed by renewed eligibility between them and place the other owner's sole live interval in the gap. For a prospective decision, withdraw one owner after its last evidence but before the actual effect. The positive controls retain continuous incarnation meaning for the first case and an enforced effect-side hold or check for the second. No sampling service or run was qualified.
