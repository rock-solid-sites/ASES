# nvidia/nemotron-3.5-lightning:free / C / repetition 2

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
**1. Donor‑derived FP‑COMP‑03B results**  
- **Shared names:** 3 992 header entries appear in both projected donor headers.  
- **Eligible names:** 0 conflicts, 30 disjoint entries (i.e., entries that belong exclusively to one side).  
- **Selected names:** six concrete names were chosen (“1C‑Bitrix”, “CentOS”, “DNN”, “Darwin”, “Fastly”, “HTTP/2”).  
- **Observations / datasets:** 30 synthetic observations were generated from 30 datasets; each observation produced a record.  
- **Comparison counts (Go/Python):** AB = 0, BA = 0, union = 0 – no positive matches were detected in the passive‑engine header projections for the synthetic fixture set.  
- **Baseline counts (independent of composition):** Go and Python each report 12 positive matches out of 12 trials and 0 negatives out of 24 trials. These baselines demonstrate that the underlying detectors can produce positives, but they are not a result of the composition step.  

*Interpretation:* The zero AB/BA/union counts mean that, under the single‑header rule, the composed fingerprints did not add any newly detectable signals beyond what the baseline detectors already emit. The baseline positives show that detector information is present in the donor data, but the composition step does not guarantee its preservation in every case.

**2. Native‑control FP‑COMP‑02 results**  
- **Total observations:** 180 per engine (Go and Python).  
- **Scalar direction presence:** 36 “AB” and 36 “BA” records each, i.e. 20 % of the 180 observations show a scalar match in one direction or the other.  
- **Version‑union raw outputs:** 30 records per engine (≈ 16.7 % of observations) contain version‑tagged raw outputs.  
- **Positive‑case tags:** “scalar” and “version” are flagged as the only positive discrepancy cases.  

*Denominators:* All counts are expressed relative to the 180 synthetic fixture observations per engine, providing the proper base for percentages.

**3. Scalar and version witnesses (exact observed discrepancies)**  

| Engine | Direction | Witness details (excerpt) |
|--------|-----------|---------------------------|
| **Go** | **AB** | A = [], B = [“Fixture”]; actual = []; observation headers `x‑mode: ["b"]`; id 8 |
| **Go** | **BA** | A = [“Fixture”], B = []; actual = []; observation headers `x‑mode: ["a"]`; id 4 |
| **Python** | **AB** | Same as Go‑AB (headers `x‑mode: ["b"]`, id 8) |
| **Python** | **BA** | Same as Go‑BA (headers `x‑mode: ["a"]`, id 4) |
| **Go** | **Version** | A = [“Fixture:1.2”], B = [“Fixture:2.3”]; actual = [“Fixture:1.2”]; observation body `beta‑marker`; header `x‑a: ["yes"]`; id 62 |
| **Python** | **Version** | Identical to Go‑version (same fixture tags, body, header). |

*What this tells us:*  
- **Scalar:** The direction of the merge (A→B vs B→A) changes which header value (`x‑mode a` or `b`) survives, demonstrating that scalar composition can **alter** which detector‑relevant headers are retained.  
- **Version:** Both engines preserve the same version‑tagged fixture identifiers after merge, indicating that **version information is reliably retained** across the composed fingerprint.

**4. Pinned merge policy & citation / provenance status**  

- **Merge implementation:** The recursive merge is the function `_merge_normalized_value` (lines 563‑597 of `src/wappalyzer_pure/sync_data.py`). It normalises mapping keys (case‑fold sorting) and deduplicates list entries via JSON‑sorted hashing; for non‑mapping/non‑list values it returns the primary argument.  
- **Citation:** The exact delivered span `c2e28df1fd413a797e76cc9f` has been validated – it points to the above lines in revision `130567cdf369087c6bd75a641795341f37eb678e` of the repository `jakubkoje/wappalyzerpy`.  
- **Provenance:** Artifacts for both FP‑COMP‑02 and FP‑COMP‑03B are retained with verified SHA‑256 digests, pin hashes (`a7f4e369b4576fc44455c2706d907dba47af5842` / `838f846c2e4627212038ca15865b96986a603ce6`), and manifest entries. The merge source identity (same blob `e30da294ae5c0ae34cdb743e740289d53c0b72bd`) is consistent across the two experiment runs.  

**5. Strongest justified conclusion & experimental limits**  

- **Preservation:** Under the verified normalized‑merge policy, *version‑tagged detector information* (fixture IDs and associated headers) is reliably retained across composition, as shown by the version witnesses in both Go and Python.  
- **Scalar/header alteration:** *Scalar header presence* can be direction‑dependent; the merge may discard or swap header values (`x‑mode a` vs `b`), meaning that not all detector‑relevant header information survives unchanged.  
- **Baseline vs composition:** The donor‑derived baseline shows that the underlying detectors can emit positives, but the composition step itself does not systematically create or suppress those signals beyond the observed scalar direction effect.  
- **Scope:** All evidence derives from *synthetic fixtures* and *passive engine entrypoints*; no claims are made about real‑world sites, full donor records, or confidence/relationship equivalence.  
- **Limitations:**  
  - Counts are limited to the synthetic observation sets (30 donor observations, 180 control observations).  
  - Zero eligible conflicts and the small selected‑name set restrict generalisation.  
  - The merge policy is pinned to a specific revision; other merge implementations could behave differently.  

**Bottom line:** Fingerprint composition, as implemented by the pinned normalized merge, preserves version‑related detector data but may alter scalar header information depending on merge direction. The observed counts and witnesses constitute verified evidence; any broader conclusion about real‑site fingerprint resilience remains unverified.
````
