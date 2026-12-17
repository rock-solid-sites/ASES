# upstage/solar-mini-4-5-free / A / repetition 1

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
Here is the assessment based on the verified artifacts retrieved.

## What was read

All four evidence calls returned `verified_artifact: true`, with matching report hashes. The donor run is FP‑COMP‑03B (run 50075567450, report sha256 df3b80a0…, 86 manifest entries, 54 donor shards); the control run is FP‑COMP‑02 (run 50071494158, report sha256 947f7d43…, 32 manifest entries, 0 donor shards). The merge source pinned in both provenance records is `src/wappalyzer_pure/sync_data.py` from jakubkoje/wappalyzerpy at revision 130567cdf369087c6bd75a641795341f37eb678e (blob e30da294…, file sha256 4442c648…). I collected the pinned recursive merge implementation and validated its citation.

## (1) Donor-derived comparison, FP‑COMP‑03B

Of 3,992 shared header names, only 30 are eligible (30 disjoint, 0 conflicts) and 30 selected; observations and datasets are both 30. The selected set is six names: 1C‑Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2. Comparison counts are zero across the board (go AB 0/BA 0/union 0; python AB 0/BA 0/union 0), and the independent baseline is 12/12 positive matches and 0/24 negative matches for each engine.

What this means: the eligible disjoint set produced no disagreements in either engine, so the donor-derived comparison cannot demonstrate detection loss — but also cannot demonstrate equivalence. The zero eligible conflicts are a selection outcome (only disjoint names were admitted), not proof that composition preserves all detector information. The baseline's 12/12 and 0/24 are independent positives/negatives of the detector under the synthetic protocol; they show the harness discriminates, not that the composition is faithful on real donor data. Scope is explicitly single-header rule projections on synthetic observations, not full donor records, live sites, or confidence/relationship equivalence.

## (2) Native control, FP‑COMP‑02 (denominators)

180 observations, both engines reporting identical counts: compatible union presence 0 of 180; scalar AB presence 36; scalar BA presence 36; version union presence 0; version union raw outputs 30. So the native baseline itself shows scalar divergences in both directions (36 each) and zero compatible-union successes, while version composition produced 30 raw outputs with none compatible. Note 36 + 36 is not a denominator of 180 here — the counts are presence tallies across the fixture sets, and the version raw-output count is 30, which is the meaningful denominator for that sub-result. The scope is full native passive entrypoints on synthetic fixtures only, with no browser, real-site, confidence/relationship, full-donor, or TypeScript-detector claim.

## (3) Exact witnesses and independence

Scalar witnesses (both engines identical): the AB case has A empty, B ["Fixture"], and the actual output empty; the BA case has A ["Fixture"], B empty, actual empty. In both, a single non-empty side is discarded, and the observation ids are 8 (AB, x-mode: b) and 4 (BA, x-mode: a). These are independent donor outputs in the sense that each is a real passive engine output on a distinct observation, not a hand-constructed value — but the "actual" is the composed/merged result, so the discarded input comes from one engine's output and the survivor is the composition. The key point is that the engine that lost its value is a real output, and the empty result is the composed output.

Version witness (both engines identical): A ["Fixture:1.2"], B ["Fixture:2.3"], actual ["Fixture:1.2"], observation id 62 with body beta-marker and x-a: yes. Again a real passive output from A versus B, but the actual is the composed output, and it retained the lower version — 1.2 rather than 2.3 — so version composition does not take the newer value. Here the discrepancy is not "one side vanished" but "the composed result picked the older of two real outputs."

Distinguishing independent from composed: in every case the A and B entries are separate engine outputs on separate observations; the actual is the merge/composition result. The witnesses therefore evidence composed behavior, and the inputs are independent evidence of each engine's own output — they do not by themselves prove either engine is wrong in absolute terms, since a single header rule may legitimately yield one value.

## (4) Merge policy and provenance/citation status

The pinned policy (lines 563–597 of sync_data.py) is a recursive merge: mappings merge key-by-key with keys sorted casefold, treating a missing/None primary or secondary as absent and recursing; lists deduplicate by JSON-marker and concatenate in order, primary first; scalar (non-mapping, non-list) values fall back to secondary when the primary is None, empty string, empty list, or empty dict, otherwise the primary wins. That is a deterministic, primary-biased scalar rule plus a union-with-dedup list rule. It is consistent with the observed version witness (primary 1.2 wins) and with the scalar witnesses (empty primary or primary-only cases yielding empty output depending on direction).

Provenance: both experiments pin the same blob, revision, repo, and file sha256, with matching report, manifest, and protocol hashes; 03 has 54 donor shards, 02 has 0. The collect returned a verified expanded span (evidence 7166384f…, ref c2e28df1…, lines 563–597, 26 added lines) with complete requested range and a partial-repository coverage caveat, and validation reports the citation valid with all_valid true, path and file hash matching. Claim entailment was not assessed. The stated evidence rule is that this is a derived view of verified state, not the original delta artifact, and unread source remains unknown. Upstream re-acquisition was not performed.

## (5) Strongest justified conclusion and limits

The strongest justified conclusion: the fingerprint composition preserves no demonstrable detector information on the 3,992 shared names in the sense that the eligible disjoint subset (30 names, 30 observations) showed zero disagreements in both engines, but the control run shows the same composition policy fails on scalar inputs in both merge directions (36 AB, 36 BA presence) and on version selection (0 of 30 compatible, retaining the lower version). So composition is not information-preserving as a general rule: it drops single-side scalar values and selects the older version, while the donor-derived result's zeros are explained by selection of disjoint, conflict-free names rather than by demonstrated equivalence. The six selected names are consistent with that policy and are not evidence of correctness.

Experimental limits: all results are synthetic observations and single-header rule projections; no browser, real site, full donor dataset, confidence/relationship equivalence, or TypeScript detector claim; the donor comparison had zero eligible conflicts by construction, so it is not a test of conflict handling; the control is native passive entrypoints on fixtures; the source is a partial repository view with unread source unknown and no upstream re-acquisition; and citation entailment was not assessed. Unknowns include whether real multi-header or conflicting records behave differently, and whether the discarded values matter to downstream detection. No new experiments were dispatched and no real-site claims are made.
````
