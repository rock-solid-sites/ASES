# nvidia/nemotron-3.5-lightning:free / A / repetition 2

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
**1.  FP‑COMP‑03B donor‑derived comparison**  
- **Shared names:** 3 992 header entries appear in both the donor projection and the reference set.  
- **Eligible (disjoint) names:** 30 entries have no key conflict; they are “eligible” for selection.  
- **Selected names (the six names the active detector matched):** 1C‑Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2.  
- **Observations / datasets:** 30 synthetic observations were generated, each compared against the 30‑member donor set; every observation produced a match among the six selected names.  
- **Baseline positives/negatives (independent control):** Go and Python baselines each recorded 12 positive matches in 12 trials and 0 negative matches in 24 trials. This shows that, under the synthetic fixture set, the detector reliably produces a positive hit but produces no negative hits.  
- **Comparison counts (Go/Python):** For every observation the AB‑ and BA‑direction unions were 0, meaning no cross‑directional overlap was observed beyond the selected six names.  

**Interpretation:** The donor‑derived projection preserves detector‑relevant information for the six selected names; the bulk of the 3 992 shared entries do not change the detector’s output. The baseline data indicate a strong positive signal but no negative signal within the limited synthetic sample.

**2.  FP‑COMP‑02 native control comparison**  
- **Total observations:** 180 synthetic fixture runs (per engine).  
- **Go engine counts:**  
  - `compatible_union_presence`: 0 / 180 (0 %)  
  - `scalar_AB_presence`: 36 / 180 (20 %)  
  - `scalar_BA_presence`: 36 / 180 (20 %)  
  - `version_union_presence`: 0 / 180 (0 %)  
  - `version_union_raw_outputs`: 30 / 180 (≈16.7 %)  
- **Python engine counts:** identical to Go for every category.  

**Interpretation:** In the native passive entry points, scalar merges produce a presence match in 36 of 180 runs (≈20 %) in either direction, while a full version‑union raw output appears in 30 runs (≈17 %). No compatible union was observed, and version‑union presence was zero.

**3.  Scalar and version witnesses**  

| Direction | Engine | Witness details (excerpt) |
|-----------|--------|---------------------------|
| **AB** (primary → secondary) | Go | `A: []`, `B: ["Fixture"]`; actual `[]`; observation headers `x‑mode: ["b"]` (id 8) |
| **BA** (secondary → primary) | Go | `A: ["Fixture"]`, `B: []`; actual `[]`; observation headers `x‑mode: ["a"]` (id 4) |
| **AB** | Python | Same pattern as Go (`x‑mode: ["b"]`, id 8) |
| **BA** | Python | Same pattern as Go (`x‑mode: ["a"]`, id 4) |
| **Version** (both engines) | Go / Python | Donor tags `A: ["Fixture:1.2"]`, `B: ["Fixture:2.3"]`; actual output `["Fixture:1.2"]`; observation body `beta‑marker`, header `x‑a: ["yes"]` (id 62) |

- **Scalar discrepancies:** The AB/BA witnesses show that the order of merge influences which fixture tags appear in the observation headers; the “actual” detector output can be empty while the observation records a header‑level tag, indicating a *direction‑dependent loss/gain* of detector information when the merge is applied.  
- **Version witness:** Both engines retain the primary donor version (`Fixture:1.2`) after merge, and the observation includes a consistent body/header pair. This demonstrates that a *version‑level merge* preserves the intended donor version tag, unlike the scalar merge which can suppress or rearrange tags.

**4.  Pinned merge policy & citation / provenance status**  

- **Pinned merge source:** Both FP‑COMP‑02 (run 02) and FP‑COMP‑03B (run 03) lock to the same Git revision `130567cdf369087c6bd75a641795341f37eb678e` of `src/wappalyzer_pure/sync_data.py` (sha256 `4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d`).  
- **Provenance records:**  
  - Pin `a7f4e369b4576fc44455c2706d907dba47af5842` (run 02) and pin `838f846c2e4627212038ca15865b96986a603ce6` (run 03) retain the artifact digests, manifest hashes, protocol hashes and the number of donor shards (0 for run 02, 54 for run 03).  
- **Citation validation:** The span `c2e28df1fd413a797e76cc9f` (lines 563‑597 of `sync_data.py`) was validated as **valid**; it exactly delivers the recursive‑merge implementation used in both experiments. The citation does **not** assess entailment, only that the referenced code block matches the delivered artifact.

**5.  Strongest justified conclusion & experimental limits**  

- **What the evidence shows:**  
  - Under the pinned merge policy (specific revision of `sync_data.py`), fingerprint composition can retain the primary donor version tag, as demonstrated by the version witness.  
  - Scalar merges are direction‑sensitive: the AB versus BA order changes which fixture tags appear in observation headers, and the detector’s “actual” output may be empty while headers retain a tag. This indicates that scalar composition does **not** uniformly preserve detector information.  
  - The baseline and control counts confirm that, within the synthetic fixture set, the detector reliably produces a positive match but never a negative one; however, the sample size (30 observations, 180 control runs) is far too small to infer behaviour on real sites or full donor datasets.  

- **Limits of the experiment:**  
  - All data derive from *synthetic* observations and a *partial* donor header projection; no real‑world browser or site measurements were performed.  
  - The donor set in FP‑COMP‑03B consists of projected headers, not complete donor records.  
  - No full‑dataset equivalence or confidence/relationship claims are made.  
  - The merge policy is pinned to a single revision; other revisions or delta‑based merges were not tested.  

- **Conclusion (concise):**  
  Fingerprint composition using the verified recursive‑merge source preserves the donor’s version identifier, but scalar merges can alter which detector‑relevant tags appear depending on merge direction. The observed positive‑only baseline and control counts reflect the limited synthetic scope; therefore, one can cautiously assert that *version‑level information is preserved*, while *scalar‑level preservation is direction‑dependent and not guaranteed* across broader datasets or real sites.
````
