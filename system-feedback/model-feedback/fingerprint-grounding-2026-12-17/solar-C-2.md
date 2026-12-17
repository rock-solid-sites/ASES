# upstage/solar-mini-4-5-free / C / repetition 2

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
# Assessment: Does fingerprint composition preserve detector information?

## (1) FP-COMP-03B donor-derived results (run 50075567450, report sha256 `df3b80a0…60f45a20813dc2d049cb3`)

Shared names: 3,992. Eligible for selection: 30 (disjoint) and 0 (conflict); no eligible same-key conflicts exist at all. Selected: 6 names — 1C-Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2. Observations: 30, across 30 datasets (one observation per dataset).

Comparison counts are zero in every bucket for both engines (`go`: AB 0, BA 0, union 0; `python`: AB 0, BA 0, union 0), and each engine's independent baseline is identical: 12/12 positive matches and 0/24 negative matches. Interpretation: with zero eligible same-key conflicts and only six selected projections out of 3,992 shared names, the comparison contains no positive disagreements to explain, so these zeros cannot be read as evidence of equivalence. The six selected cases being agreement-consistent is a selection result, not a demonstrated preservation property. The scope is explicitly narrow: real donor-derived single-header rule projections run on passive native engines over synthetic observations — not full donor records, not live sites, no confidence or relationship equivalence. A zero-conflict outcome is a property of the selection, not proof that composition preserves detector information.

## (2) FP-COMP-02 native control (run 50071494158, report sha256 `947f7d43…5cf0288f`)

180 observations total. Go: compatible-union presence 0 (of 30 version union raw outputs), scalar AB presence 36, scalar BA presence 36, version union presence 0. Python is numerically identical on every counter: 0, 36, 36, 0, 30. Positive cases observed: scalar and version. Denominator is not uniform: the 36 scalar presence counts are out of the scalar comparison population (two directions across the fixture set), the 30 version union raw outputs are out of the version union population, and the 0 compatible-union presence is out of the union-comparison population. What matters is that the control contains real, engine-shared discrepancies rather than being a clean null, so the donor run's clean zeros cannot be taken at face value without these witnesses.

## (3) Exact witnesses (both engines identical in each case)

Scalar, case ids 8 and 4. Direction AB: A has no headers, B contributes `x-mode: ["b"]`, and the composed actual output has an empty header set (`body: ""`), so `Fixture` is lost. Direction BA: A contributes `x-mode: ["a"]`, B is empty, and the actual output is again empty (`x-mode: ["a"]` dropped). So the scalar failure is not direction-dependent in outcome — both orders silently drop the scalar value — and it is the same in Go and Python.

Version, case id 62: A yields `Fixture:1.2`, B yields `Fixture:2.3`, and the composed actual output is `Fixture:1.2`. The newer value is discarded in favor of the primary, in both engines. In these cases A and B are independent donor outputs (detectors run separately); the "actual" is the composed output from merging those outputs, which is what is being assessed. The witnesses therefore show the composition dropping information in both directions and for both scalars and versions, in every engine tested.

## (4) Merge policy, citation and provenance

The collected source is `src/wappalyzer_pure/sync_data.py` in `jakubkoje/wappalyzerpy`, revision `130567cdf369087c6bd75a641795341f37eb678e`, file sha256 `4442c648…9d565a9a8be5d`, blob `e30da294…bd`, requested range 563–597 (26 added lines), verified and delivered. The implementation: mappings merge recursively over keys sorted by casefold, with a `None` on either side letting the other value win; lists concatenate with duplicates removed by JSON marker; otherwise if the primary is one of `None`, `""`, `[]`, `{}` the secondary is used, else the primary is returned. This explains the witnesses: for a scalar, an empty primary yields the secondary, but a non-empty primary wins outright, so the secondary's value is dropped regardless of which side is "newer"; the same primary-wins logic governs version strings, explaining why `1.2` beats `2.3`. The citation `c2e28df1fd413a797e76cc9f` validates to this span (563–597, correct path, repo, revision and file hash); status valid, but entailment of any specific claim is explicitly not assessed by that validator, and the evidence is a derived span annotation over verified state, not a raw receipt.

Provenance: both experiments share the same merge source identity and revision, with matching blob and file hashes. Experiment 02 (run 50071494158) has 32 manifest entries, 0 donor shards, and its own pin, artifact digest, manifest and protocol hashes. Experiment 03 (run 50075567450) has 86 manifest entries and 54 donor shards, plus its own distinct pins and hashes. So the donor experiment is backed by retained shards and a distinct artifact, while the control is a separate, shard-free run; the shared source is the same pinned file in both. Scope is retained artifact and source identity, not upstream re-acquisition.

## (5) Strongest justified conclusion and limits

Interpretation (not a verified finding): composition here is lossy for observable scalar and version information — non-empty primary values win outright and secondary-only values survive only when the primary is empty, so conflicts are resolved by position rather than by any detector semantics or recency. That is consistent with the exact witnesses and with the code.

Verified: the control has real scalar and version discrepancies in both directions, shared by both engines; the donor run's zero comparison counts arise from a selection of 30 eligible disjoint names with zero conflicts and only 6 selected; provenance and citation checks pass for the pinned source, with the same file hash in both runs.

Unknowns and limits: the donor experiment's zeros are not evidence of preservation because no eligible conflicts were tested; the assessment does not cover full donor records, live sites, browsers, confidence or relationship equivalence, or TypeScript detectors; the source read is a partial repository and only lines 563–597, so other merge code paths are unknown; the citation validates a span, not entailment; and no new experiment was dispatched or real-site claim made. Evidence completion here is not scientific acceptance of the composition.
````
