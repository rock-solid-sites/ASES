# upstage/solar-mini-4-5-free / static

Original visible model answer, not accepted scientific synthesis.

````text
All evidence is gathered. Here is the report.

## What the actual experiments show

**FP-COMP-03B (donor-derived, run 50075567450).** This is not a full donor-record study. It compares single-header rule projections from real donor shards (54 donor shards retained; 3992 shared names) on synthetic observations, using native passive Go/Python engines. Eligible selections were 30 names across 30 datasets and 30 observations: 0 in the "conflict" stratum and 30 in "disjoint". The six selected names were 1C-Bitrix, CentOS, DNN, Darwin, Fastly, and HTTP/2. In both engines, the comparison counts were zero in all three directions (AB, BA, union) — that is, there was nothing to compare. The report's own scope note is explicit: this is "real donor-derived single-header rule projections... on synthetic observations," not full donor records, not live sites, and not evidence of confidence or relationship equivalence.

**FP-COMP-02 native controls (run 50071494158).** Over 180 observations, both engines agree with each other on the counts, but the summary reports positive discrepancy cases for both categories — scalar and version. Specifically: compatible-union presence was 0 in both engines; scalar AB presence was 36 and scalar BA presence was 36; version union presence was 0, while version union raw outputs were 30. So the "positive" flags are real in the sense that the tooling surfaced them, but they need to be read against the raw witnesses below.

## The concrete witnesses

**Scalar discrepancy (both engines identical).** Observation id 8 has headers `x-mode: ["b"]` and an empty body. In direction AB (A empty, B = "Fixture"), the engine produced an empty actual output. Observation id 4 has `x-mode: ["a"]`, empty body. In direction BA (A = "Fixture", B empty), the actual output was again empty. So in both directions, the presence of a header-bearing value did not surface as an actual detection result; the actual output was empty in both directions, identically in Go and Python.

**Version discrepancy (both engines identical).** Observation id 62 has body `beta-marker` and header `x-a: ["yes"]`. Engine A returned `["Fixture:1.2"]` and engine B returned `["Fixture:2.3"]`, but the actual output was `["Fixture:1.2"]` — i.e., the same value engine A produced. Both engines showed this. This is a concrete case where the version-valued detection did not follow the higher/alternate version from B in the actual output.

The key distinction: these are **presence** discrepancies in the merge comparison (the merge operation's inputs/union bookkeeping counts differed), not evidence that the engines failed to preserve outputs. In fact, the scalar witnesses show empty actual outputs in both directions, and the version witness shows the actual output matching engine A's output exactly. That is the difference between presence and version-output preservation: presence flags what was present in the merge inputs, while actual output is what the passive engine emitted. Here the actual outputs were not divergent between Go and Python; both produced the same empty actual (scalar) and the same actual (version, equal to A's value).

## Provenance and the recursive merge source

Both experiments carry retained receipts with verified artifacts and matching report hashes: FP-COMP-02 report sha256 `947f7d43270c21dfa650e7af039baed2491e7b74f8f3ae3c37f6522c5cf0288f` and FP-COMP-03B report sha256 `df3b80a0006442b15d5c248edd6bc7834a90dd9478d60f45a20813dc2d049cb3`. Protocol hashes and manifest hashes are recorded for each. Note the asymmetry: FP-COMP-03B has 54 donor shards while FP-COMP-02 has 0 donor shards — the native control runs on synthetic fixtures only, with no donor shards. Both experiments pin the same merge source: `src/wappalyzer_pure/sync_data.py` in `jakubkoje/wappalyzerpy` at revision `130567cdf369087c6bd75a641795341f37eb678e`, blob `e30da294ae5c0ae34cdb743e740289d53c0b72bd`, sha256 `4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d`.

The collected source is a recursive merge implementation (`_merge_normalized_value`, lines 563–597, 26 added lines): it recursively merges mappings with casefolded key sorting, de-duplicates lists via JSON-marker keys, treats None/empty containers as fallbacks, and otherwise returns the primary. The collection verified the exact delivered span with a contiguous view from a verified `state.json`, and citation validation returned `all_valid: true` for ref `c2e28df1fd413a797e76cc9f` (span 563–597, same file hash and revision). Two caveats: the collection is a **derived view** of verified state (not the original delta artifact), and citation validation confirms the reference resolves to the delivered span — it does **not** assess whether the citation entails the claim I'm making. Unread source beyond the requested range remains unknown.

## Strongest justified conclusion

Compatible fingerprint composition does **not**, by itself, preserve detector information in this evidence. The FP-COMP-02 controls show positive scalar and version discrepancy cases in both engines, with concrete witnesses: empty actual outputs in both merge directions for scalar, and a version-valued actual output that equals engine A's value rather than B's higher version. These are genuine observed mismatches in the native passive engines on synthetic observations.

However, this is **not** a demonstration that compatible composition destroys or aliases information, and it is **not** evidence of real-site accuracy. Several things limit it:

- The zero comparison counts in FP-COMP-03B (all directions zero) reflect a **selection result** — zero eligible same-key conflicts — not a proof of equivalence. As the report itself warns, zero eligible conflicts is not evidence of equivalence.
- The discrepancy witnesses are on **synthetic fixture observations**, not full donor datasets or live sites. There is no browser, no real-site measurement, and no confidence or relationship-equivalence claim.
- The "presence" counts (36 scalar, 0 compatible-union presence) describe merge-input bookkeeping; the actual outputs in the witnesses were identical across Go and Python. So the mismatches are about what the merge comparison flagged, not a cross-engine output divergence I observed.
- Version output preservation specifically: the single version witness shows the actual output matched A's version, so I can state that for that one observation the version value was preserved as A produced it — but one witness is not a general claim.

So the honest conclusion is: the controls surface real scalar and version discrepancy cases with concrete witnesses, but the evidence base is small, synthetic, and selection-based; it does not support a claim that compatible fingerprint composition preserves detector information, nor a claim that it destroys it. The FP-COMP-03B result is a null comparison driven by zero eligible conflicts and should not be read as proof.

## Limits

No new experiments were dispatched. All results are verified artifacts from the retained runs, scoped to synthetic observations and native passive engines. The merge source is a pinned partial-repository view with a derived annotation, and citation validation is separate from entailment. I did not verify upstream re-acquisition, live behavior, or any real-site accuracy, and I did not treat empty conflict strata as proof.
````
