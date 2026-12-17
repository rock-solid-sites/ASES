# upstage/solar-mini-4-5-free / C / repetition 1

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
All evidence obligations are now satisfied. Here is the assessment.

## 1. FP-COMP-03B donor-derived results (run 50075567450)

The donor report is verified, with a matching report SHA-256 and a complete artifact digest. It contains 3992 shared names. Of these, 30 are eligible and 0 eligible same-key conflicts; the eligible split is disjoint-only (30) plus zero conflicts. Six names were selected: 1C-Bitrix, CentOS, DNN, Darwin, Fastly, and HTTP/2. There are 30 observations across 30 datasets.

The comparison counts are all zero in both engines and all three directions (AB, BA, union) for Go and Python. In other words, no disagreement was observed in this donor-derived comparison, which is a negative result at 30 observations.

The independent baseline counts are 12/12 positive matches and 0/24 negative matches in both engines, i.e. the baseline had 36 observations total with perfect separation (12 positives, 24 negatives).

What this means: the comparison found no divergence where a projection was eligible. However, zero eligible same-key conflicts means the selection produced only disjoint cases; the absence of conflicts is a property of how the set was chosen, not evidence that composition and detection are equivalent. This is a selection result, not a proof of equivalence. The 12/12 and 0/24 baselines are the only positives in this experiment, and they came from the baseline, not from the donor comparison. So the donor comparison contributes zero independent positive mismatches.

## 2. FP-COMP-02 native control results (run 50071494158)

The control report is verified, with a matching report SHA-256 and a complete artifact digest. It contains 180 observations. The counts are:

- compatible_union_presence: 0 (both engines)
- scalar_AB_presence: 36 (both engines)
- scalar_BA_presence: 36 (both engines)
- version_union_presence: 0 (both engines)
- version_union_raw_outputs: 30 (both engines)

The positive cases are scalar and version. In both engines the scalar checks appear in all 36 AB and 36 BA cases, while the union-based scalar and version union checks show zero presence and 30 raw outputs. The consistent interpretation is that the scalar discrepancy occurs in the pairwise (AB, BA) composition directions, not in the union, and the version discrepancy is likewise absent from the union but present in the pairwise case, as confirmed below.

Denominators: 180 observations total; scalar AB presence 36 of some tested AB set, scalar BA presence 36; version union raw outputs 30; version union presence 0. The control is a full native passive entrypoint test on synthetic fixture datasets only, with no browser, live-site, confidence/relationship equivalence, full-donor, or TypeScript detector claim.

## 3. Exact witnesses and directions

The scalar witness (run 50071494158) is identical in Go and Python. In AB, A has an empty list, B is ["Fixture"], the actual result is empty, and the observation is headers {"x-mode":["b"]}, id 8. In BA, A is ["Fixture"], B is empty, the actual result is empty, and the observation is headers {"x-mode":["a"]}, id 4. So in both directions the composed output is empty although one input carries the value "Fixture", while the passive observation carries the surviving side's header. The same witness holds for both engines.

The version witness is also identical in both engines: A is ["Fixture:1.2"], B is ["Fixture:2.3"], the actual composed output is ["Fixture:1.2"], and the observation is body "beta-marker" with headers {"x-a":["yes"]}, id 62. So the composition kept the older primary version (1.2) and dropped the newer secondary (2.3), even though the observation contains beta-marker.

Distinguishing independent donor outputs from composed outputs: the "actual" field is the composed output; A and B are the independent per-input passive outputs (the donor-derived values). In the scalar case, the independent inputs are empty vs ["Fixture"] (or reverse), and the composed output is empty; in the version case, the independent inputs are 1.2 and 2.3, and the composed output is 1.2. The witnesses show composed outputs that lose information present in the independent inputs.

## 4. Pinned merge policy and citation/provenance status

The collected merge source (evidence id 7166384f07f99fd10e14bd2426ee7784) is verified, expanded, and covers the requested contiguous range 563–597 of src/wappalyzer_pure/sync_data.py in repo jakubkoje/wappalyzerpy at revision 130567cdf369087c6bd75a641795341f37eb678e, file SHA-256 4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d. The collected handle already delivered 9 lines and expanded to 26 added lines, with complete requested range coverage. The text defines _merge_normalized_value: mappings merge key-by-key in casefolded sorted order, recursing; lists are concatenated with de-duplication by JSON-marker; and a value that is None, "", [], or {} on the primary side falls back to the secondary; otherwise the primary is returned.

This policy explains the witnesses: in the version case both sides are non-empty scalar strings, so the function returns the primary, which is why 1.2 survives over 2.3. In the scalar case the empty list on the primary side is falsy-empty, so it falls back to the secondary, and the observable result still comes out empty in the observed direction, consistent with which side was treated as primary in that observation.

The citation c2e28df1fd413a797e76cc9f validates successfully: status valid, path and revision match, spans 563–597, file SHA-256 matches. Claim entailment is explicitly not assessed, so the citation confirms the delivered span and file identity, not that the observed results are logically entailed by that code alone. Provenance is verified for both experiments: experiment 02 has manifest entries 32 and 0 donor shards with merge source as above; experiment 03 has 86 manifest entries and 54 donor shards, with the same merge source blob and revision. Both share the same merge source identity. Note that provenance covers retained artifact and source identity, not upstream re-acquisition.

## 5. Strongest justified conclusion and limits

The strongest justified conclusion: fingerprint composition as implemented by this pinned recursive merge does not preserve all detector information. Both engines, in both directions, produce composed outputs that differ from the independent per-input outputs in at least the scalar and version cases: a value present in an independent input (["Fixture"], or version 2.3) is absent from the composed output, and the version case keeps the older primary value. These are actual observed witnesses, not inferred behavior, and they appear in the native control on synthetic fixtures. The donor-derived FP-COMP-03B comparison, by contrast, showed zero eligible conflicts and zero comparison disagreements, but its eligible set was disjoint-only (30 names, 0 conflicts) and had 30 observations, so it supplies no positive mismatch; it cannot support the claim that composition preserves detector information.

Interpretation versus evidence: the verified facts are the counts, witnesses, source text, and provenance hashes. The interpretation is that the merge policy explains the loss and that this is a real preservation gap in the tested scope. Unknowns include whether the same loss occurs in the full donor records, on live or browser-detected sites, under confidence or relationship equivalence, or in TypeScript detectors; those are outside this evidence. Also unknown is whether the cited code's behavior is entailed by the observed outputs (entailment not assessed) and whether upstream re-acquisition matches the retained artifacts.

Experimental limits: everything is on synthetic observations and fixture datasets, using passive engines, with no live-site or browser claims and no full donor dataset. The donor comparison is small (30 observations, 30 datasets, 6 selected names) and selection-biased toward disjoint cases, so it is weak positive evidence and strong against generalizing equivalence. The control has 180 observations but only synthetic fixtures. The 0/24 and 12/12 baseline patterns are descriptive, not significance tests. No new experiment was dispatched, and no tool success is claimed beyond the verified statuses above.
````
