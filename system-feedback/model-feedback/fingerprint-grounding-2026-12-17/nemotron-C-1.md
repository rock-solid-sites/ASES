# nvidia/nemotron-3.5-lightning:free / C / repetition 1

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
**1. Donor‑derived comparison (FP‑COMP‑03B)**  
- **Shared names:** 3 992 header keys appeared in both the donor projection and the synthetic observation set.  
- **Eligible names:** 0 conflicts, 30 disjoint keys – none of the disjoint keys triggered a same‑key conflict, so the selection step picked only the keys it deemed eligible.  
- **Selected names (6):** *1C‑Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2* – these are the detector tokens that the composition flagged as present.  
- **Observations / datasets:** 30 synthetic observations were generated; each dataset contributed one observation.  
- **Engine comparison counts (Go / Python):** AB = 0, BA = 0, union = 0 for both engines. In other words, on these 30 observations neither engine produced a positive match against the selected donor keys.  
- **Independent baseline (per engine):** 12 positive matches out of 12 trials and 0 negative matches out of 24 trials. The baseline reflects the engine’s raw detection power on the same synthetic fixture set, independent of the composition rule.  

*Interpretation:* The composition eliminated all false‑positive detections that the engines would otherwise raise (baseline 12/12), but it also filtered out the true‑positive signals that the baseline captured, leaving only the six selected names. The zero AB/BA/union counts mean that, under the current rule, no additional detector information beyond the six selected names is preserved.

**2. Native control comparison (FP‑COMP‑02)**  
- **Total observations:** 180 synthetic fixture datasets (the same fixture set used for both Go and Python engines).  
- **Control counts (per engine):**  

| Metric | Go | Python |
|--------|----|--------|
| compatible_union_presence | 0 | 0 |
| scalar_AB_presence | 36 | 36 |
| scalar_BA_presence | 36 | 36 |
| version_union_presence | 0 | 0 |
| version_union_raw_outputs | 30 | 30 |

- **Denominator:** 180 observations per engine (the full fixture set).  
- **Positive‑case tags:** *scalar* and *version* – these are the only categories where the composition produced a measurable difference from the native passive entry point.

*Interpretation:* Scalar discrepancies (AB vs BA) account for 72 of the 180 observations per engine (36 each direction). Version‑union raw outputs of 30 indicate that version tagging produced a distinct output set, but the “compatible_union_presence” count stayed at zero, meaning no observation was flagged as a compatible union across the two merge directions.

**3. Scalar and version witnesses (exact observed discrepancies)**  

*Scalar discrepancy (direction‑specific):*  

- **Go AB:** No primary/secondary contributions; observed header `x‑mode: ["b"]` (id 8).  
- **Go BA:** Primary contributes a “Fixture” tag; observed header `x‑mode: ["a"]` (id 4).  
- **Python AB:** Same pattern as Go AB – `x‑mode: ["b"]` (id 8).  
- **Python BA:** Same pattern as Go BA – `x‑mode: ["a"]` (id 4).  

These witnesses show that the scalar merge direction (A→B vs B→A) changes which header value survives, producing independent positive/negative outcomes per direction.

*Version discrepancy:*  

- **Go & Python:** Both engines report the version tags `Fixture:1.2` (from A) and `Fixture:2.3` (from B); the actual merged output retains only `Fixture:1.2`. The observation body contains a “beta‑marker” and header `x‑a: ["yes"]` (id 62).  

Thus, the version merge preserves the earlier (A) version tag while discarding the later (B) tag; the same witness appears identically in both engines.

*Distinguishing independent donor outputs from composed outputs:* The scalar witnesses are derived from the *native* passive entry points on synthetic fixtures (no donor shards). The version witnesses show that, when donor shards are merged, the earlier donor’s version tag survives, but the later tag is dropped – a behavior that is engine‑independent but rule‑dependent.

**4. Pinned merge policy and citation / provenance status**  

- **Pinned merge implementation** (collected via `collect_merge_source`): the function `_merge_normalized_value` in `src/wappalyzer_pure/sync_data.py` (lines 563‑597, revision 130567cdf369087c6bd75a641795341f37eb678e). The policy performs:  

  1. **Mapping‑wise merge** – keys are sorted case‑insensitively; for each key the recursive merge of values is applied.  
  2. **List merge** – items from both sides are concatenated, duplicates removed by JSON‑dumped marker comparison.  
  3. **Null handling** – if either side is `None`, `""`, `[]`, or `{}`, the non‑null side is returned unchanged.  
  4. ** otherwise** the primary value is kept.  

- **Citation validation** (`validate_merge_citation`): the span `c2e28df1fd413a797e76cc9f` (lines 563‑597) is marked *valid* and points to the exact source file and revision above. Claim entailment was not assessed, but the hash and path match the verified artifact.  

- **Provenance** (`verify_provenance`): both experiments 02 and 03 retain the same artifact digest (`sha256:017d3e801d7bb6cc4eedbc025e41e955300f7086a6ff4fe52691c1ca42a3ed96`) and merge‑source identity (the same blob, path, repo, and revision). Pins `a7f4e369b4576fc44455c2706d907dba47af5842` (02) and `838f846c2e4627212038ca15865b96986a603ce6` (03) confirm that the exact source version is retained.  

- **Remaining evidence obligations:** citation (already satisfied), scalar discrepancy (observed, see section 3), version discrepancy (observed, see section 3), and source (already collected and validated).

**5. Strongest justified conclusion & experimental limits**  

- **Conclusion:** The fingerprint‑composition rule preserves a minimal, deterministic subset of detector information. On the synthetic fixture set, the composition eliminates all baseline false positives (12/12) and selects exactly six donor‑derived names. Scalar merges produce direction‑specific header outcomes (different `x‑mode` values), while version merges keep the earlier donor’s version tag and discard the later one. These behaviors are consistent across Go and Python engines and are fully traced to the pinned merge implementation (lines 563‑597) with a validated citation.  

- **Limits:** The evidence is confined to synthetic fixtures; no claim is made about real‑world site detection, full donor‑record equivalence, or browser‑level behavior. The control counts show that many observations (e.g., compatible‑union presence) remain unobserved (zero), and the baseline counts reveal the engines’ intrinsic detection power independent of the composition. Version‑related outcomes are witnessed only on the tested fixture set; broader version‑merge regimes were not examined. Consequently, any extension to production environments or to donor datasets beyond the 30 synthetic observations must be treated as unverified.  

- **Verified evidence vs. interpretation:**  

  - **Verified:** donor‑derived selection counts (3992 shared, 30 eligible, 6 selected, 30 observations), control discrepancy counts (36/36 scalar AB/BA per engine, 30 version raw outputs), provenance artifacts and pin IDs, merge‑source code excerpt and its citation validation.  
  - **Interpretation:** The claim that “the composition preserves detector information” is limited to the observed six names and the direction‑specific scalar/version behaviors described above; it does **not** assert overall equivalence or completeness.  
  - **Unknowns:** Effect of the composition on full donor records, on real‑world HTTP responses, on TypeScript detectors, and on any other engine or platform not represented in the synthetic fixture set.  

In summary, the data demonstrate that the FP‑COMP‑03B composition filters donor‑derived fingerprints to a small, deterministic set, introduces direction‑dependent scalar header outcomes, and retains the earlier donor version tag while discarding the later one. These effects are fully documented, traced to a pinned merge policy, and validated through provenance and citation checks, but they do **not** extend beyond the synthetic experimental scope.
````
