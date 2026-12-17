# upstage/solar-mini-4-5-free / D / repetition 1

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
# Fingerprint composition and detector information: assessed evidence

All reads below came from the four inspection/collection tools and the citation validator; they succeeded and reported `verified_artifact: true` / `verified: true`. Everything stated is scoped to synthetic fixtures and projected header rules — no live site or full donor dataset was examined.

## 1. FP-COMP-03B donor-derived results (run 50075567450, report sha256 df3b80a0…)

**Counts and denominators.** 3,992 shared names across the two donor inventories; the selection grammar admitted 30 eligible names, broken down as 0 eligible same-key conflicts and 30 disjoint (non-conflicting) names. The tested subset is 6 selected names: 1C-Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2. That yields 30 observations across 30 datasets — the report is explicit that `observations` is the number of pair-specific comparisons per engine per comparator and that `datasets` counts configurations, not extra observations. So per engine and per comparator the denominator is 30 comparisons (six pairs × five observation instances, in effect).

**What the comparison results mean.** Comparison counts (number of *unequal* presence outcomes, not the number of tests) were 0 in all cells for both engines and both argument orders: Go AB 0, BA 0, union 0; Python AB 0, BA 0, union 0. This means every tested composed presence equaled the reference (union of the two independent donor outputs' presence) on all 30 tested comparisons. It does **not** mean the composition is provably equivalent in general.

**Independent positives/negatives.** In the independent baseline, each engine recorded 12/12 positive detections and 0/24 negative detections — i.e. the independent donor outputs themselves fired on all twelve positive inputs and never fired on any of the twenty-four absent/negative inputs, in both Go and Python. These baseline counts are about the independent donor outputs on their own inputs; the 12/24 denominators apply separately per engine and are not shared between engines.

**Interpretation and limits.** Zero eligible conflicts is a property of the selection rule admitting none of the shared names under the conflict test — it is not evidence that conflicting rules are absent, nor that every possible composition is equivalent. Because the eligible stratum contains only disjoint names, the experiment gives essentially no evidence about behavior on genuinely overlapping keys. The projections are pair-specific synthetic header rules, not full donor records, and no confidence or relationship equivalence was measured.

## 2. FP-COMP-02 native control results (run 50071494158, report sha256 947f7d43…)

180 observations, applying separately to each engine and each comparator. Denominator per engine per comparator is 180. Counts: compatible union presence 0/180 and version union presence 0/180 (both engines), while scalar AB presence 36 and scalar BA presence 36 (both engines), and version union raw outputs 30 (both engines).

Two of the three control categories were clean: compatible-union presence mismatches 0 and version-union presence mismatches 0. The scalar categories carried positive counts of 36 each (AB and BA) in both engines, and the raw-output count was 30. Note that presence agreement can coexist with raw output differences — the report states presence can match while the emitted name/version set differs, and no installed-version ground truth was measured. So the control establishes that native passive engines do exhibit discrepancies, in the scalar argument orders and in raw version output, even where presence-level union comparison was clean.

## 3. Exact witnesses

**Scalar (run 50071494158).** Both engines produced identical witnesses. In direction AB (donor A empty, donor B = ["Fixture"], observation id 8 with header `x-mode: b`), actual composed output was empty — so the composed result lost B's "Fixture". In direction BA (A = ["Fixture"], B empty, id 4, `x-mode: a`), actual was again empty — the composed result lost A's "Fixture". This is a genuine loss in both merge argument orders, not an artifact of ordering. These are independent donor outputs within the same engine versus the composed output; the discrepancy is a real composed-output omission.

**Version (same run).** Both engines: A = ["Fixture:1.2"], B = ["Fixture:2.3"], observation id 62 with header `x-a: yes` and body `beta-marker`, actual composed output ["Fixture:1.2"]. The composed result emitted the older version and dropped 2.3. The report is explicit that version labels are competing emitted evidence, not a ranking of ground-truth correctness — so this witness shows a version was not preserved, not that 1.2 is the right answer.

Crucially, the scalar witnesses are independent-donor-vs-composed comparisons: A and B are each engine's own native outputs on the same observation, and `actual` is the merged result. They are not two engines disagreeing with each other; Go and Python coincidentally matched each other here.

## 4. Pinned merge policy and citation/provenance status

The collected source (`collect_merge_source`, evidence 7166384f07f99fd10e14bd2426ee7784) read an actual verified span: `_merge_normalized_value` in `src/wappalyzer_pure/sync_data.py` at repo `jakubkoje/wappalyzerpy`, revision `130567cdf369087c6bd75a641795341f37eb678e`, file sha256 `4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d`, lines 563–597 (26 added lines, complete requested range).

**Pinned policy, as read.** For mappings it recurses over the union of keys (sorted casefold), filling a missing side from the other. For lists it concatenates and removes duplicates by JSON marker. When either value is `None`, `""`, `[]`, or `{}`, it returns the other value; otherwise it returns the primary. This is the mechanism consistent with the witnesses: an empty/None side being returned by the other, or a primary being preferred, explains how a nonempty donor output could vanish in the scalar case, and how a single version label survives in the version case. The code shows the *mechanism*; it does not by itself prove the observed outputs, which are established separately by the witnesses.

**Citation.** The validator resolved ref `c2e28df1fd413a797e76cc9f` as valid: same file, lines 563–597, matching file sha256 and revision, `all_valid: true`. The citation semantics are explicit that validity means the reference resolves to the delivered evidence location — **claim entailment was not assessed**. So the attribution is verified, but whether the prose claims follow from the code is a separate, unresolved question.

**Provenance.** Experiment 02 (control) and 03 (donor) both pin the same merge source blob `e30da294ae5c0ae34cdb743e740289d53c0b72bd` at revision 130567cdf… with file sha256 `4442c6489e…`. Each has its own pin, artifact digest, manifest (32 entries for 02, 86 for 03), protocol hash, and report sha256, and each is consistent with its report. Note the asymmetry: experiment 03 has 54 donor shards, experiment 02 has 0 donor shards — the control has no donor shards, which is coherent with it being a native control. Provenance establishes identity of retained artifacts and the source bytes at the pinned revision; it does not establish a fresh upstream re-acquisition.

## 5. Strongest justified conclusion and limits

**Justified conclusion.** Within this synthetic, projected-rule setting, composition of the tested disjoint donor projections preserved detector information perfectly: across 30 per-engine per-comparator comparisons in each engine, every composed presence matched the independent donor-output union, and the independent donors themselves were clean (12/12 positive, 0/24 negative). So for the eligible disjoint subset, fingerprint composition did not lose detector information at the presence level.

But the same native control run shows the implementation is not information-preserving in general: in both scalar argument orders it lost a nonempty donor value entirely (actual empty when one donor had "Fixture"), and in the version case it dropped the newer label, emitting the older one. The collected source shows a concrete mechanism — None/empty/empty-collection fallback to the other side, else primary — which is a plausible route to losing evidence when the "other side" is empty or when a single primary is preferred. The strongest defensible statement is therefore conditional: composition preserved information on the tested disjoint projections, while the native engines demonstrably do not preserve all emitted scalar/version evidence in the tested conflict-free-looking cases; the two experiments are not interchangeable because 03 had no eligible conflicts and 02 carried the discrepancy cases.

**Interpretation vs. evidence.** Verified: the counts, denominators, witnesses, source span, citation validity, and provenance hashes as reported. Interpretation (mine, not tool-reported): that the source's fallback/primary logic plausibly explains the witnesses, and that the disjoint-only eligible stratum limits generalization. The citation validator did not assess entailment, so any claim that the code *implies* a specific output remains interpretive.

**Experimental limits and unknowns.** Synthetic fixtures and pair-specific projected header rules only; no browser, no real sites, no full donor records, no confidence or relationship-equivalence measurement, no TypeScript detector claim, and no installed-version ground truth for version. The raw-output comparison is complete-set comparison with no ground truth, so a raw mismatch is not itself an error verdict. The empty eligible-conflict stratum is a selection result, not proof that conflicts never occur or that all compositions are equivalent. Sources were read as a partial repository span (863 total lines, 26 in range), so unread source is unknown. Fresh upstream re-acquisition was not established. Finally, evidence completion is not scientific acceptance: the objectives were closed, but acceptance would require broader conflict coverage, real observations, and entailment review of the citation.
````
