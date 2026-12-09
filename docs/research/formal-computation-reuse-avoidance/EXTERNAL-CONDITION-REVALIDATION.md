---
title: External-condition revalidation — website certificate migration case
version: 0.1.0
program: EDASES
layer: Research
document_type: Experimental Result
status: Experimental
authority: Derived
canonical_repository: ases
last_updated: 2026-12-09
related_documents:
  - docs/research/kernel-0/Minimum-revalidation-at-commit.md
  - docs/research/formal-computation-reuse-avoidance/README.md
---

# External-condition revalidation — website certificate migration case

## Observation and comparison

An independently operated website-hardening process initially accepted a valid certificate chain. A proposed expansion added established security standards, TLS testing, DNS issuance controls and periodic regression checks. Subsequent investigation found that both sampled managed-hosting sites served an intermediate with an ECDSA P-256 CA key, despite currently valid TLS and negotiated hybrid X25519MLKEM768 key agreement. Chrome announced prospective distrust of P-256 CA keys on December 3, 2026, effective March 15, 2027; Google Trust Services announced revocation of affected intermediates by that date. Both announcements preceded the initial review. The problem was information selection and requirement freshness, not absence of information or failure of current TLS.

The proposed CAA hardening action also became conditional on migration-compatible issuance. Provider-managed renewal reduces work but does not demonstrate future compatibility. No practical cryptographic break is inferred from these announcements. Observations are of sampled public endpoints, not exhaustive dependency coverage.

Sources: [Chrome, Dec 3](https://blog.google/security/keeping-https-connections-safe-in-chrome/); [GTS, Dec 3 updated Dec 7](https://developers.google.com/public-key-infrastructure/updates/december2026-issuing-ca-defaults); [Cloudflare, Dec 3](https://blog.cloudflare.com/project-quantum-leap/).

## Candidate generalization

An acceptance claim is conditional on the continuing validity of its requirement, external assumptions, observation scope and dependency model. Present validity, prospective validity and adaptability are distinct judgments. A change can invalidate the sufficiency of an acceptance result without invalidating the historical observation or modifying the system. A proposed improvement can become unsafe in combination with a changed prerequisite. Maintain evidence and disposition separately.

Relation to [minimum revalidation at commitment](../kernel-0/Minimum-revalidation-at-commit.md): both concern preserving decisions under changes in the conditions that determine them. The website case is outside Kernel-0; its uncontrolled external sources and incomplete dependency inventory preclude claiming the earlier finite-model sufficiency theorem establishes coverage here. Exact tag matching is a conservative instrument only under reviewed vocabulary, inventory, source coverage and freshness assumptions. Unknown dependencies or event scope and stale sources need explicit review. An unmatched event is not proof of irrelevance.

## Initial qualification

The website owner retained its technical artifacts separately. Fourteen synthetic fixtures were executed against an explicit modeled validity-only rule, which passed two and failed twelve; revised offline selective-revalidation implementation passed all fourteen and all twelve pre-existing header fixtures. The model is not an archived historical executable. These tests cover future distrust, renewal, relevant/unrelated event matching, incomplete coverage, unknown scope, expired review windows, CAA sequencing and malformed evidence. They establish fixture discrimination, not monitoring completeness, real-world semantic relevance or realized cost savings.

## Further research

Compare full reassessment, selective revalidation and no revalidation using identical event streams and independently adjudicated required actions. Include omitted dependencies, ambiguous events, rescinded/changed policies, correlated failures, sources not reporting events, provider changes and evidence expiry. Measure false retention, unnecessary invalidation, detection latency, deadline misses and the total cost of inventory upkeep, retrieval, interpretation, matching and tests. Separate automated detection and deterministic matching from novel interpretation and review. The two-site certificate migration is a time-bounded operational qualification case, not evidence for universal adoption.

Preserve source history, counterexamples and independently checkable evidence. Do not elevate this candidate to an ASES normative requirement or modify Kernel-0 on the basis of this case.
