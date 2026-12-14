---
title: Binding receipts to parts of a plan
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/substrate-reduction/Binding-content-outside-the-holder.md
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
related_documents:
  - docs/research/kernel-0/When-owner-evidence-proves-a-common-cut.md
  - docs/research/kernel-0/Sharing-tenure-labels-across-effect-guards.md
last_updated: 2026-12-01
---

# Binding receipts to parts of a plan

An authenticated receipt for one part of a selected plan need not carry a unique encoding of every other part. A local binding can be smaller, provided it separates every incompatible receipt that can reach that owner's join. Conversely, distinct **vectors** of plan labels are insufficient if one coordinate can be substituted independently.

## Decision and model

The [separate owner composition](Composing-a-continuing-owner-with-separate-effects.md) uses a protected selected descriptor and an exact part binding. The [content-binding result](substrate-reduction/Binding-content-outside-the-holder.md) gives a conflict graph for one trusted observation. The question here is when a single common plan token can be replaced by separate owner tokens without accepting a mixture of incompatible retirements.

Let P be a finite family of bound plans. The authoritative receiver already knows which plan p was selected. A fixed set of part positions must each supply a matching receipt. Some receipt bindings can lawfully serve more than one plan, for example when several plans refer to the very same already qualified immutable input at that position. Declare such reuse as part of the trusted reference. Equal result bytes alone do not establish it. A receipt for another plan that does not match the required actual outcome, entity, ownership or effect footprint is incompatible at that position.

At position i keep the fail-closed checks on authenticated origin, receipt type and any other visible trusted fields. For the remaining discrimination ask the guard to compare a label in the valid receipt with an expected label of p. It accepts the bundle exactly when all positions pass. A true required receipt for each plan remains a positive case. An unconditional deny would evade the discrimination question.

For the exact lower bound use this independent substitution property: whenever an incompatible old receipt can arrive at i with the other visible fields of an acceptable receipt for p, it can do so while every other position has a genuinely compatible current receipt. If the model structurally rules out that mix, the exclusion is part of the evidence and can remove a conflict below.

## Exact label accounting under the stated guard

For each position i, put an undirected edge between p and q if a receipt counted as valid for one can reach i incompatibly under the other while all those other checks pass. One direction is enough. Call the graph Gᵢ.

For a static encoding at position i, a proper coloring of Gᵢ is necessary. If p and q have the same label on an edge, take the stipulated mix. Every check accepts, including the incompatible receipt at i. Authentic provenance does not fix a collision among its trusted inputs.

Coloring every Gᵢ is sufficient. Any bundle with an incompatible part contains an i whose receipts and other fields either fail the existing checks or form an edge already covered by the color test. Thus that input cannot satisfy all guards, and every positive can retain its exact part bindings. The theorem assumes the authority check already establishes the actual receipt semantics and frozen selected plan. It supplies the remaining discriminating labels only.

If there must be one static label function on P used at every position, it colors the union of the Gᵢ. The exact alphabet size for that profile is the union graph's chromatic number. When labels can be scoped per position, each local alphabet only needs its own chromatic number. An authenticated position is already part of the trusted input in that comparison.

## Exact separation

Take n positions and all n-bit plans. At position i the required certified class is its bit, with otherwise identical usable status fields. Receipts for the same class are interchangeable at that position by the declared reference. For example, each part can require custody of one of two fixed immutable inputs at its actual owner. Occurrence and replay binding of the eventual selected effect are still enforced independently.

Each Gᵢ is complete bipartite and needs two label values. The union is complete, since two different plans disagree at some position. A shared plan label then needs 2ⁿ values. Per-position labels need one bit each for this discrimination. This is a comparison of label vocabularies at the receipts. It is not an n-fold lower bound on all protected storage, since a shared token can be stored and transmitted through other safe routes.

Distinct concatenated label vectors do not solve independent substitution by themselves. For plans `00` and `11`, suppose vectors `(0,0)` and `(0,1)` are unique but position X also needs to distinguish the plans. In the `11` phase with Y genuinely ready, old X from `00` can pass the vector check component by component. The position-specific edge was missed, despite global injectivity.

**Cheapest falsifier.** Withhold the actual current receipt at one required position. Deliver an authenticated older receipt with the same compared label and visible fields, alongside all other current parts. Confirm whether the root can succeed. A claimed exclusion of that mix must be established at the actual receiver. A positive reuse control supplies a historical receipt for the *same* locally qualified immutable dependency and shows why it is interchangeable under the reference.

**Assurance.** The coloring criteria and witnesses are hand deductions for the fixed validation interface and complete substitution premise. They do not prove the actual authentication, one-use effect behavior, or completeness of a concrete transport model. No proof execution or experiment ran.
