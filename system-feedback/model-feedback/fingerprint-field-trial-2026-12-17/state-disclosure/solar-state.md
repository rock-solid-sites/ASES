# upstage/solar-mini-4-5-free / state

Original visible model answer, not accepted scientific synthesis.

````text
## Summary of findings

**Research question.** I checked whether compatible fingerprint composition (merging two fingerprint records) preserves the detector information that each side provides. The short answer from the evidence: the merge operation behaves as a well-defined union/merge on the data structures it touches, but this did *not* preserve detector information in the FP-COMP-02 control, where real discrepancies were observed in both engines.

### FP-COMP-03B (donor-derived projection)

The verified artifact (`verified_artifact: true`, run 50075567450) reports:

- **Shared names: 3,992.**
- **Eligible names:** `conflict: 0`, `disjoint: 30`.
- **Selected names (6):** `1C-Bitrix`, `CentOS`, `DNN`, `Darwin`, `Fastly`, `HTTP/2`.
- **Observations / datasets: 30 / 30.**
- Comparison counts for both engines (`go` and `python`) are all zero across `AB`, `BA`, and `union`.

Two important limits. First, the tool's own scope note says this covers "real donor-derived single-header rule projections, native Go/Python passive engines on synthetic observations," explicitly *not* full donor records, live sites, confidence/relationship equivalence. Second, the zero eligible same-key conflicts is described as "a selection result, not proof of equivalence." I agree with that caveat: an empty conflict stratum cannot serve as evidence that composition preserves detector information, because no conflict case was available to test. The 30 selected observations and 30 datasets are the real counts to quote, not the 3,992 shared names, which is a projection-level total.

### FP-COMP-02 (native controls)

The verified artifact (`verified_artifact: true`, run 50071494158, 180 observations) reports a positive discrepancy in **both** `scalar` and `version` cases, for **both** Go and Python. Counts: `scalar_AB_presence: 36`, `scalar_BA_presence: 36`, `version_union_raw_outputs: 30`, and `compatible_union_presence: 0` / `version_union_presence: 0`. So zero cases showed compatible-union behavior; the mismatches are real and counted, not inferred.

### Concrete witnesses

**Scalar discrepancy (`x-mode`).** In both engines, direction AB: `A = []`, `B = ["Fixture"]`, actual output `[]`, observation id 8 (header `x-mode: [b]`). Direction BA: `A = ["Fixture"]`, `B = []`, actual output `[]`, observation id 4 (header `x-mode: [a]`). In each case the merged output is empty even though one side contributes `"Fixture"`.

**Version discrepancy (`Fixture` versions).** In both engines, `A = ["Fixture:1.2"]`, `B = ["Fixture:2.3"]`, actual output `["Fixture:1.2"]`, observation id 62 (body `beta-marker`, header `x-a: [yes]`). The later version 2.3 is lost; the earlier version survives.

Both engines produced identical outputs in every witness above. That is worth stating precisely: engine agreement on these fixtures does **not** demonstrate correctness — the same wrong result appeared in both. This is the key distinction the task asks for: **presence** of information (a key or version being carried) versus **version-output preservation** (the correct version/value being carried). Here the scalar witness shows presence collapsing to an empty result, and the version witness shows output being preserved but as the *wrong* (older) version.

### Provenance and the actual recursive merge source

`verify_provenance` confirms retained receipts for both experiments. FP-COMP-02: run 50071494158, pin `a7f4e369b4576fc44455c2706d907dba47af5842`, artifact digest `sha256:017d3e801d7bb6cc4eedbc025e41e955300f7086a6ff4fe52691c1ca42a3ed96`, report sha256 `947f7d43270c21dfa650e7af039baed2491e7b74f8f3ae3c37f6522c5cf0288f`, manifest sha256 `7d84352aa555411f8a1af03c9c13058cfc67b23f7a678d0bbe7951432c466ca4`, protocol sha256 `464953779f9dfe66afef93670681a874a440a883672cb92ef59038b4ffb2b4be`, 32 manifest entries, **0 donor shards**. FP-COMP-03B: run 50075567450, pin `838f846c2e4627212038ca15865b96986a603ce6`, artifact digest `sha256:8ff9201627aa47fc6c25d8679fe0a7b4da5757c6065c86debc742629052f376f`, report sha256 `df3b80a0006442b15d5c248edd6bc7834a90dd9478d60f45a20813dc2d049cb3`, manifest sha256 `981fa7e65d22e8c30fabcf8d63025aea6cc31afbe0805c85937bd0876dbce9ec`, protocol sha256 `8fdafc4ce3ac1d4dc4f77d26598d3a6fc7d155106aedd3d1c60c4f2bcda741fd`, 86 manifest entries, **54 donor shards**. Both reference the same merge source: `src/wappalyzer_pure/sync_data.py` in `jakubkoje/wappalyzerpy` at revision `130567cdf369087c6bd75a641795341f37eb678e`, file sha256 `4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d`, blob `e30da294ae5c0ae34cdb743e740289d53c0b72bd`.

The `collect_merge_source` call (evidence `7166384f07f99fd10e14bd2426ee7784`) returned a verified, expanded partial-repository view: `src/wappalyzer_pure/sync_data.py`, total 863 lines, requested range 563–597, 26 added lines, `complete_requested_range: true`. The delivered recursive-merge helper `_merge_normalized_value` (lines 563–597) handles mapping merges (keys unioned with `str.casefold`, recursing), list merges (deduped by JSON marker, order preserved from `[*primary, *secondary]`), and scalar fallback where `None`/`""`/`[]`/`{}` in primary yields secondary, else primary. Note the provenance scope: "Retained artifact and source identity, not upstream re-acquisition," and the collection is "partial repository," so unread source remains unknown.

`validate_merge_citation` on ref `c2e28df1fd413a797e76cc9f` returned `all_valid: true`, pointing to that same path/range/file hash. I should be clear that this validates the citation resolves to the delivered span; the tool explicitly reports `claim_entailment: not_assessed`, so the span's existence as cited is verified, but it does not by itself prove the observed behavior follows from that code.

### Strongest justified conclusion

On the actual evidence, compatible composition does **not** demonstrably preserve detector information in the FP-COMP-02 control. Two independent discrepancies (scalar and version) occurred in both native engines, with concrete witnesses showing an empty merged output for a single present value and loss of the newer version. Therefore any claim that composition preserves detector information is not supported; the data supports the opposite for these cases. The FP-COMP-03B donor projection cannot overturn or confirm this, because it contained zero eligible conflicts — an empty stratum is a selection outcome, not a proof of equivalence. The merge implementation is a plain recursive union/merge with deduplication, which explains mechanically why an empty primary plus a present secondary, and a version tie resolved to the older value, are plausible outcomes of the recorded logic; but I only cite it as the retained source identity, and I have not verified entailment from that code to each observed output.

### Limits

- All experiments ran on **synthetic** observations/fixtures; there is no browser, no real site, no full donor dataset for FP-COMP-02, and no confidence or relationship-equivalence claim.
- FP-COMP-03B is a projection of "real donor-derived single-header rule projections" — not full donor records, and not live-site accuracy. I make no claim about real-site accuracy.
- The zero-conflict donor stratum is uninformative about equivalence; absence of a failing case there is not absence of a problem.
- Provenance confirms retained artifacts and source identity, not upstream re-acquisition; the merge source collection is partial (unread source unknown).
- Both engines agreeing on identical wrong outputs is not evidence of correctness.
- Citation validation confirms the reference resolves to the delivered span; it does not assess claim entailment.
- No new experiments were dispatched, per your constraint.
````
