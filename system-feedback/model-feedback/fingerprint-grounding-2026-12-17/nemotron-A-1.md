# nvidia/nemotron-3.5-lightning:free / A / repetition 1

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
**1. Donor‑derived FP‑COMP‑03B results (shared / eligible / selected / observations)**  
- **Shared names:** 3 992 headers were present in the donor projection.  
- **Eligible names:** 30 names were flagged as “disjoint” (no key‑conflict) and 0 had a “conflict” flag; eligibility is therefore purely a conflict‑free count.  
- **Selected names (the detectors that survived the single‑header rule):** 1C‑Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2 – six names were chosen from the eligible pool.  
- **Observations / datasets:** 30 synthetic observations were generated, one per dataset; each observation was compared against the six selected detectors.  
- **Cross‑engine comparison counts (Go / Python AB/BA unions):** `AB = 0`, `BA = 0`, `union = 0` for both engines.  
- **Independent baseline counts:** Go and Python each show 12 positive matches out of 12 trials and 0 negative matches out of 24 trials when the baseline “single‑header” rule is applied.  

**Interpretation & limits:** The zero AB/BA unions indicate that, within this synthetic set, the Go and Python passive engines never simultaneously flag the same header pair. The baseline numbers show that each engine individually can produce positives, but the comparison field tells us nothing about *composition* effects because the observations are not merged donor records – they are independent projections. No claim about real‑site equivalence can be drawn.

---

**2. FP‑COMP‑02 native control comparison counts (with denominators)**  
- **Total observations per engine:** 180 synthetic fixtures.  
- **Go engine:**  
  - `compatible_union_presence`: 0 / 180 (0 %)  
  - `scalar_AB_presence`: 36 / 180 (20 %)  
  - `scalar_BA_presence`: 36 / 180 (20 %)  
  - `version_union_presence`: 0 / 180 (0 %)  
  - `version_union_raw_outputs`: 30 / 180 (≈16.7 %)  
- **Python engine:** identical distribution (36/180 each for AB/BA, 30/180 raw version outputs, 0 compatible unions).  

**What the numbers mean:** 20 % of the scalar‑direction comparisons show a unidirectional presence (AB or BA), while roughly one‑sixth of the version‑direction comparisons produce raw outputs. No “compatible union” was ever observed, i.e., the two engines never jointly flagged a compatible set of headers in these fixtures.

---

**3. Scalar merge directions & version witness (independent donor vs composed outputs)**  

*Scalar direction (from the counter‑example)*  
- **Go AB:** A = [], B = ["Fixture"], actual = [], observation headers `x‑mode` = ["b"]  
- **Go BA:** A = ["Fixture"], B = [], actual = [], observation `x‑mode` = ["a"]  
- **Python AB & BA:** mirror the same pattern (A/B swapped, `x‑mode` = ["b"] or ["a"]).  

These witnesses show that, when the two scalar directions are merged, the resulting header set is **direction‑asymmetric**: the “Fixture” appears only on one side depending on merge order, and the observed `x‑mode` header reflects that ordering. No single merged header set captures both directions simultaneously.

*Version witness*  
- **Go & Python:** A = ["Fixture:1.2"], B = ["Fixture:2.3"], actual = ["Fixture:1.2"], observation body = "beta‑marker", headers `x‑a` = ["yes"].  

Here the merge preserves the **higher‑version tag** (`Fixture:1.2`) as the actual output, while the lower‑version tag (`Fixture:2.3`) is present in the “B” pool but does not become the actual result. This indicates that version metadata can influence the merged outcome, but only insofar as the merge logic selects the newer (or higher‑ranked) tag.

**Distinction:** The scalar witnesses arise from *independent* donor‑output projections (no merge), whereas the version witness comes from the *composed* merge of two donor shards within the same revision. The two categories are therefore not directly comparable for preservation claims.

---

**4. Pinned merge policy & citation / provenance status**  

- **Pinned revisions:**  
  - FP‑COMP‑02 (run 50071494158) → pin `a7f4e369b4576fc44455c2706d907dba47af5842`  
  - FP‑COMP‑03B (run 50075567450) → pin `838f846c2e4627212038ca15865b96986a603ce6`  

- **Merge source (common to both):** `src/wappalyzer_pure/sync_data.py` at revision `130567cdf369087c6bd75a641795341f37eb678e` (SHA‑256 `4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d`).  

- **Citation validation:** ref `c2e28df1fd413a797e76cc9f` (lines 563‑597 of the above file) was verified as **valid**; the citation records the exact delivered span and the file SHA‑256 matches the provenance artifact.  

- **Provenance receipts:** both experiments retain manifest, protocol, and artifact digests that bind the merge source to the run‑id, confirming that the same pinned revision was used for the donor‑derived and control experiments.

---

**5. Strongest justified conclusion & experimental limits**  

- **What the evidence shows:**  
  - Fingerprint composition (merge of donor headers) does **not** uniformly preserve the detector information that each engine would output independently. Scalar merges produce direction‑specific header sets, and version merges retain only the highest‑ranked version tag.  
  - Control counts reveal that only a minority of observations (≈20 % scalar, ≈17 % version) exhibit any presence, and never a “compatible union” across engines.  
  - Provenance and citation for the merge implementation (`sync_data.py` at the pinned revision) are fully verified; the code that performs the merge is known and reproducible.  

- **What cannot be claimed:**  
  - Because the datasets are synthetic fixtures and the observations are limited to 180 per engine, results **do not generalise** to real‑world sites, full donor records, or production‑grade fingerprint pipelines.  
  - The zero AB/BA unions and the direction‑asymmetric scalar witnesses are **specific to the test fixtures**; they do not prove that fingerprint composition *always* loses or alters detector data.  
  - No statement about *confidence*, *relationship equivalence*, or *browser‑side behaviour* can be supported by this evidence.  

- **Bottom line:** Within the scope of the verified synthetic experiments, fingerprint composition **fails to preserve** the full set of detector outputs in a deterministic way; it introduces direction‑dependent and version‑dependent artefacts. The merge policy and its citation are sound, but the experimental domain is confined to controlled synthetic fixtures, so any broader claim about preservation or degradation in real usage would be unsupported.
````
