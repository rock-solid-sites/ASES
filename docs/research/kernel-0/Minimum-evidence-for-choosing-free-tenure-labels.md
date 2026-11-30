---
title: Minimum evidence for choosing free tenure labels
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Tenure-reuse-and-delayed-admission.md
  - docs/research/kernel-0/Sharing-tenure-labels-across-effect-guards.md
  - docs/research/kernel-0/Reusing-tenure-labels-over-future-replacements.md
related_documents:
  - docs/research/kernel-0/How-much-currentness-must-survive.md
last_updated: 2026-12-01
---

# Minimum evidence for choosing free tenure labels

To certify one reusable tenure label, a trusted source can disclose a selected safe option without disclosing its complete list of stale exposures. For a batch of mutually conflicting grants, the minimum summary alphabet is a covering design. The needed evidence for choosing a safe allocation can be much smaller than the evidence for exact currentness queries on every candidate.

## Decision and fixed cut

The [shared-label result](Sharing-tenure-labels-across-effect-guards.md) gives exact admission with known exposure lists. This study asks what trusted summary of those exposures suffices when the owner only needs one usable allocation. It does not need to answer whether every individual label is reusable. The [exact currentness query](How-much-currentness-must-survive.md) is a different observational contract.

Fix n available label values. An unknown blocked set B contains exactly b of them, with every b-subset possible. A blocked label could admit a still-deliverable stale request if reused for any grant in this batch. The q new grants mutually conflict and may otherwise use any distinct labels. They must all be activated, with `1≤q≤n−b`. The holder observes the same trusted inputs in each case except one authenticated summary s selected by a knowledgeable discloser. It chooses the q labels from those inputs. The declared proof scope uses a fixed protected activation cut. It does not require the summary to serve other observation or future allocation predicates.

## Exact minimum alphabet

For any summary value, the decoder selects one q-subset A of labels. Correctness requires `A∩B=∅` whenever that summary is used for B. An alphabet of m values therefore corresponds to a repertoire F of at most m q-subsets such that every b-subset B is disjoint from at least one member of F. Conversely, for any such repertoire, the discloser can select one disjoint member for its actual B. Fixed-order assignment maps its values to the q new grants. This proves that the minimum alphabet size is the smallest such repertoire.

Equivalently, the complements of the q-subsets have size n−q, and every b-subset must occur within one complement. The minimum is the covering number `C(n,n−q,b)` for those parameters. This counts successful allocation choices, not representations of the blocked set itself. Lists that differ by grant change this problem. The [list-coloring result](Sharing-tenure-labels-across-effect-guards.md) supplies the guard for the more general fixed cut.

Three exact cases illustrate the trade-off:

- **One requested label.** At least b+1 summary values are necessary. Any repertoire of at most b selected singletons can all be blocked together. Fix b+1 candidate labels and disclose an available one to attain the bound. It can happen that none of the remaining n−b−1 labels is ever chosen, even though some are available in every history.
- **Enough room to make b+1 disjoint batches.** If `n≥q(b+1)`, the same lower bound b+1 is tight for a q-grant batch. With at most b options one can choose one blocker from each and complete a b-subset, making every option unusable. With b+1 disjoint options, at most b can be hit.
- **Exactly enough unblocked labels.** If `n=b+q`, each B leaves exactly one possible output, its complement. The alphabet needs `binom(n,q)` values and is attained by identifying that complement. There is no compression against exact membership of B in this case.

If at most b labels are blocked, the same repertoire covers smaller sets by extending them to b for the existence proof. If only some blocked sets can actually occur, count the covering problem on that smaller family. No exact order of retired attempts is needed for this response.

## Assurance at the actual allocation

A count of b known blocked labels does not establish that a chosen label is unblocked. If the source cannot soundly distinguish enough cases to issue its summary, the existence of a small alphabet has no enforcement force. The response must be bound to the actual effect scope, the batch and the cut. Before use protect the old-exposure premise against changes, or validate the specific answer under the current guard. An unacknowledged source reset, delayed effect fork or changed conflict scope can invalidate it.

The one-cut optimum need not preserve all later allocation opportunities. A safe current choice may force a later conflict if unaffected credentials remain live. To promise repeated selective replacement, apply the [future allocation criterion](Reusing-tenure-labels-over-future-replacements.md) to the resulting authorized choices. A privacy promise could further restrict which choices the discloser may emit. This calculation requires only exact safe choice and does not claim a particular leakage bound over repeated requests.

**Cheapest falsifier.** Enumerate the candidate's possible outputs as abstract grants. If at most b outputs are possible, choose a blocked set hitting each option. In the tight-capacity case compare two histories with different unique free complements and the same claimed summary. Then separately hold a formerly unblocked request path across the summary cut to falsify use without freshness protection.

**Assurance.** The covering characterization and tight cases are hand deductions for exact complete positive responses in the stipulated fixed-allocation profile. They do not prove complete discovery of real old paths, online scheduling feasibility, or a runtime source that can issue the summary.
