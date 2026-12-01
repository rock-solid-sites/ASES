---
title: Proving no acceptance across owner replacement
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Independently-replaceable-work-unit-positions.md
  - docs/research/kernel-0/Restoring-history-without-restoring-authority.md
  - docs/research/kernel-0/When-a-fence-attests-that-authority-never-issued.md
last_updated: 2026-12-01
---

# Proving no acceptance across owner replacement

An Attachment Point can close its present admission route while a former Execution's exact request remains unresolved. A definitive absence answer must cover every feasible historic opportunity to accept that request. A history witness from the current owner is sufficient when it certifies inherited coverage for the whole queried range. The same witness restricted to the current owner leaves prior opportunities open. [Work Unit continuity](Independently-replaceable-work-unit-positions.md) · [Recovery of historical observations](Restoring-history-without-restoring-authority.md)

## A bounded recovery model

Fix one operation identity and its binding to a stable scope, a position, and a request lifetime. The relevant event is actual authoritative acceptance of that identity. A finite acyclic graph represents the ownership lineages still compatible with retained route evidence. Each start-to-end path is a feasible lineage from the earliest possible admission to the query cut. Its vertices are intervals of authority, including splits of one tenure wherever an evidence witness only covers part of it. Authorized restoration and rollback matter through the lineages still possible. The graph and identity include every admission route in this model. Recovery must first reject an inconsistent set of lineage evidence with no feasible path.

For each vertex, the retained facts can establish either that acceptance was impossible there or that complete history for this operation observes no acceptance there. Call both kinds of interval covered. Assume the query has no positive witness and the remaining evidence factors as follows. For each feasible path and each uncovered vertex on it, one consistent history may accept there and nowhere else, and another consistent history may accept nowhere. The exact placement of acceptance within a vertex is irrelevant. Later recovery observations in this model may have lost the event and any directly attributable reply. A successor record whose semantics forces the operation to be unaccepted would change the model by covering that interval or excluding the affected history.

## The coverage criterion

Within this profile a definitive no-acceptance answer is valid exactly when every vertex on any feasible path is covered. If every such interval is covered, an accepted history would need an event at a covered vertex on its path, contradicting that evidence. If a feasible path has an uncovered vertex, the two histories permitted by the factorization premise have identical recovery inputs and different truthful answers. A total observer answering exact absence cannot implement both. It can expose the unresolved result and still use fully evidenced decisions for unrelated operations.

With an explicit graph, mark vertices reachable from the start and vertices from which the end is reachable, then check coverage of their intersection. This costs two graph traversals plus inspection of the coverage marks. The criterion uses a coverage union over possible paths. A set containing one covered vertex on every path can leave most of the actual admission opportunities unresolved. For example, two possible old tenures lead to a common, cleanly closed successor. Its record is present on every lineage, including one where an earlier owner accepted the request. If a rule instead required an approval from *every* vertex on a lineage before any acceptance, a missing approval at one vertex could exclude that lineage's whole certificate. That has a different acceptance predicate. [Excluding historical approval certificates](When-a-fence-attests-that-authority-never-issued.md)

A permanent answer that the operation never accepted and cannot accept later has an additional obligation. Every presently possible future route for this identity must enforce its closure, or future acceptance could invalidate the claim. A cut-qualified answer can remain true as history when later activity is allowed.

## Composing history across handovers

A successor can carry cumulative coverage without keeping the former Execution resident. Start with a trusted initial interval with no predecessor admission. Extend its certified coverage at each handover by verifying an exact final predecessor summary of the newly covered window and an authoritative route switch that rules out an interval between predecessor coverage and the start of successor custody. Bind the new summary to the same operation identity and semantics, its time or journal extent, and its covered lineage. A new handover verifies all possible predecessor lineages if route recovery leaves alternatives. Induction gives coverage up to the new cut. Silence from one inaccessible predecessor leaves its interval uncovered unless another surviving witness covers it. Repeated approval of the current record cannot extend coverage into that interval.

**Disposition.** The attachment-facing continuity contract can expose a typed absence response with a declared evidence cut. Exact absence can be a derived view of complete trusted history even if currentness is selected at a different authority boundary. A final negative response used to permit reuse or release also needs the corresponding prospective closure.

**Basis and cheapest falsifier.** This is a hand-derived equivalence for the stated finite lineage and factorized opportunity model. The proof obligations are path completeness, interval coverage, construction of the two retained-evidence-equivalent histories, and positive admission exclusion after any claimed permanent closure. Its cheapest model check is to ask whether a mandatory handover record or surviving accepted-output observation eliminates the proposed single-acceptance history at an uncovered vertex. If it does, refine the retained-evidence model before applying necessity. No implementation, distributed trial, or general exact absence API was qualified.
