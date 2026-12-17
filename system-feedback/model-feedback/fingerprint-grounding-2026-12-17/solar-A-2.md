# upstage/solar-mini-4-5-free / A / repetition 2

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
## Evidence summary

I read the verified FP-COMP-03B and FP-COMP-02 artifacts, their provenance records, and the exact recursive-merge source span, then validated the citation. All reads returned `verified_artifact: true`; the two counterexample witnesses and citation validation also succeeded.

## (1) FP-COMP-03B donor-derived results

Run 50075567450, report SHA-256 `df3b80a0…d2d049cb3`. The comparison has 3,992 shared header names; the eligible set splits into 0 conflicts and 30 disjoint names. The selected names are 1C-Bitrix, CentOS, DNN, Darwin, Fastly and HTTP/2, with 30 observations across 30 datasets. For both engines (Go and Python), comparison counts are zero for AB, BA and union.

These zeros mean the selected disjoint projections agreed directionally on every synthetic observation — not that the fingerprint composition preserves detector information in general. The independent baseline reports 12 positive matches out of 12 positive trials and 0 matches out of 24 negative trials for each engine. Those are the independent true-positive and true-negative positives/negatives for the baseline. The zero eligible conflicts are a selection outcome of the data, not evidence of equivalence.

## (2) FP-COMP-02 native control results

Run 50071494158, report SHA-256 `947f7d43…83c37f6522c5cf0288f`. There are 180 observations. Both engines report:

- compatible union presence: 0 of 180
- scalar AB presence: 36
- scalar BA presence: 36
- version union presence: 0
- version union raw outputs: 30

Positive cases observed: scalar and version. The denominators are 180 observations for the absence counts; the raw-output count is 30 for version. The scalars are 36 each, and the version witnesses involve two engine-specific actual outputs. No browser, live-site, full-donor, confidence/relationship equivalence, or TypeScript-detector claim is supported.

## (3) Witnesses

Scalar witness (observation ID 8 and 4): with A empty and B containing "Fixture" (`x-mode: b`, ID 8), both engines produced an empty actual output; the reverse (A "Fixture", B empty, ID 4) also produced an empty output. These are actual passive detector outputs on synthetic observations, not composed outputs.

Version witness (observation ID 62, body `beta-marker`, headers `x-a: yes`): A = "Fixture:1.2", B = "Fixture:2.3"; both engines actually returned "Fixture:1.2", i.e. the primary value, losing the higher version.

Distinguishing independent donor outputs from composed outputs: the scalar and version observations above are detector outputs from the passive engines on synthetic inputs; they are not merged/fingerprint-composed results. The composed outputs are the merge-source behavior described below, and the FP-COMP-03B comparison counts are the composed/selection side.

## (4) Pinned merge policy and citation/provenance

The merge source is `src/wappalyzer_pure/sync_data.py` in `jakubkoje/wappalyzerpy` at revision `130567cdf369087c6bd75a641795341f37eb678e`, blob `e30da294ae5c0ae34cdb743e740289d53c0b72bd`, SHA-256 `4442c648…a8be5d`. The collected evidence ID is `7166384f07f99fd10e14bd2426ee7784`, status `expanded`/`verified`, partial repository coverage, requested range lines 563–597, 26 added lines, 9 already delivered. The visible policy is a recursive normalized merge: mappings merge key-by-key with casefolded sorted keys and None as an empty/absent side; lists merge by JSON marker deduplication (order-preserving, set-like, so duplicate suppression and ordering can change semantics); and a scalar `None`, `""`, `[]` or `{}` primary falls back to secondary, otherwise the primary wins.

Citation validation: ref `c2e28df1fd413a797e76cc9f` is valid, spanning lines 563–597 with the same file hash, repository and revision; `all_valid: true`. `claim_entailment` is `not_assessed` — the citation resolves the delivered span, but it does not by itself establish that the span entails any particular claim. Provenance: FP-COMP-02 and FP-COMP-03 both record the same merge source; 03 has 54 donor shards and an 86-entry manifest, 02 has 0 donor shards and 32 manifest entries. Provenance confirms retained artifact and source identity, not upstream re-acquisition. The collected view is a derived annotation of verified state (`state_sha256 986864cc…`, `delta_sha256 28fbdd7a…`), and raw receipt hashes apply to the original artifact.

## (5) Strongest justified conclusion and limits

The justified conclusion is narrow: on synthetic observations, the native passive engines' scalar and version merge behavior does not preserve information in both directions — the scalar merge dropped a present key in both directions, and the version merge favored the lower version — and these are reproducible across Go and Python. The FP-COMP-03B donor-derived single-header projections, limited to 30 disjoint eligible names with 0 conflicts, showed no comparison differences in either engine, but that is a selection result from a small disjoint subset, not a demonstration that fingerprint composition preserves detector information broadly.

Unknowns and limits: the 02 fixture results are synthetic only; there is no full donor dataset, live-site or browser evidence, no confidence or relationship-equivalence claim, and no TypeScript detector claim. The 03 eligible set is entirely disjoint, so conflict behavior was not exercised. The merge policy's list deduplication and casefolded key handling may alter ordering or duplicate semantics, but the observed cases here do not test those directly. The citation is validated as a span, not as entailment, and unread source outside lines 563–597 is unknown. No new experiment was dispatched and no real-site claims are made.
````
