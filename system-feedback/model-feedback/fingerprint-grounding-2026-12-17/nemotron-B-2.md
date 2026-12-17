# nvidia/nemotron-3.5-lightning:free / B / repetition 2

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
**1. Donor‑derived comparison (FP‑COMP‑03B)**  

- **Shared names:** 3 992 names appear in both donor inventories.  
- **Eligible names (selection grammar):** 30 names are admitted as “disjoint”; zero names fall into the conflict stratum.  
- **Selected names (tested subset):** 6 concrete names – 1C‑Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2.  
- **Observations / configurations:** 30 pair‑specific comparisons were performed per engine (Go/Python).  
- **Comparison outcomes:** For every selected pair the engine‑level `comparison_counts` report *AB*, *BA* and *union* as **0** unequal outcomes – i.e., all 30 observations matched between the composed and the reference (independent donor) output.  
- **Baseline detections:** On independent donor runs the Go and Python baselines each recorded 12 positive matches out of 12 trials and 0 negative matches out of 24 trials.  

*Interpretation:* The zero‑discrepancy result shows that, within the synthetic‑header projection space, the composed projection never diverged from the union of the two independent donor outputs for the tested name set. The baseline numbers demonstrate that each donor alone can produce positives, but they do not speak to composition behaviour.

**2. Native‑control comparison (FP‑COMP‑02)**  

- **Observations per engine:** 180 synthetic fixture tests were run for Go and another 180 for Python (total 360 engine‑comparator instances).  
- **Control counts (denominator = 180 each):**  

| Comparator | Go | Python |
|------------|----|--------|
| `scalar_AB_presence` | 36 | 36 |
| `scalar_BA_presence` | 36 | 36 |
| `version_union_presence` | 0 | 0 |
| `version_union_raw_outputs` | 30 | 30 |
| `compatible_union_presence` | 0 | 0 |

- **Positive cases listed:** *scalar* and *version* (i.e., discrepancies were observed under these two comparator modes).  

*Interpretation:* In 36 of the 180 scalar‑AB (or BA) tests the presence of a name in the composed output differed from the presence expected from the independent donor union. The version‑union test recorded no presence mismatches, but 30 raw‑output mismatches were observed, meaning the full emitted name/version set differed even when presence agreed.

**3. Scalar merge directions & version witnesses (counter‑example data)**  

- **Scalar AB/BA witnesses (Go & Python):** For the *AB* direction the composed output lacked the header `x‑mode: ["b"]` that appeared in the B‑only donor output, while the *BA* direction missed `x‑mode: ["a"]`. Each engine entry lists three actual native outputs: independent donor A, independent donor B, and the composed *actual* output. The witnesses therefore demonstrate that merging order (A then B vs B then A) can change which donor‑specific headers survive in the composition.  

- **Version witnesses (Go & Python):** Both engines emitted a version‑tagged observation `Fixture:1.2` for donor A and `Fixture:2.3` for donor B; the composed *actual* output retained only `Fixture:1.2`. The observation field carried a `beta‑marker` header, showing that version information from one donor was dropped while the other persisted.  

*Key distinction:* The scalar witnesses isolate **order‑dependent presence** of individual headers; the version witnesses show that **version metadata** from one donor can be suppressed in the merged artifact, even when presence of other names agrees.

**4. Pinned merge policy & citation / provenance status**  

- The recursive merge implementation is pinned to **revision `130567cdf369087c6bd75a641795341f37eb678e`** of the repository `jakubkoje/wappalyzerpy`.  
- The exact source span delivered (lines 563‑597 of `src/wappalyzer_pure/sync_data.py`) is identified by the evidence reference **`c2e28df1fd413a797e76cc9f`**.  
- `validate_merge_citation` confirms the reference resolves to that span with a matching file SHA‑256 (`4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d`).  
- Provenance records (`verify_provenance`) retain the experiment receipts, manifest hashes, and the same merge‑source file identity for both FP‑COMP‑02 (run 02) and FP‑COMP‑03B (run 03). The provenance metadata state that the receipt and manifest identify the *retained* artifact at the pinned revision; they do **not** constitute a fresh upstream fetch or a guarantee of model‑level truth.  

**5. Strongest justified conclusion & experimental limits**  

- **What the data show:** In the synthetic‑fixture regime, fingerprint composition (via the pinned merge routine) can **alter detector‑relevant headers and version tags** compared with the union of independent donor outputs. Scalar merge order matters, and version metadata from one donor may be lost.  
- **What the data do **not** show:** The experiments used only synthetic observations and a restricted set of six selected names; they do not address real‑world web‑site fingerprinting, full donor record coverage, or confidence/relationship equivalence. The zero‑discrepancy results in the donor‑derived projection (FP‑COMP‑03B) reflect a narrow header‑projection space, not general fingerprint preservation.  
- **Verified evidence vs interpretation:**  
  - *Verified*: provenance hashes, pinned merge source, valid citation, concrete counts from the control and donor reports, and the exact witnessed mismatches in scalar and version counters.  
  - *Interpretation*: Claims that “fingerprint composition always preserves detector information” or that “the observed discrepancies are typical of production use” go beyond the evidence.  
  - *Unknowns*: Behaviour on live sites, with arbitrary rule sets, across the full 3 992‑name donor inventories, or regarding functional equivalence of detected technologies.  

**Bottom line:** Within the controlled synthetic testbed, fingerprint composition does **not** guarantee preservation of donor‑specific detector information; scalar merge order and version handling can introduce independent positives/negatives. The findings are rigorously rooted in the recorded provenance and merge‑source citation, but their applicability to real‑world fingerprinting remains untested and should be regarded as limited to the described experimental scope.
````
