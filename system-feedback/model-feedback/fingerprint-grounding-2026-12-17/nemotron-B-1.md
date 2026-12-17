# nvidia/nemotron-3.5-lightning:free / B / repetition 1

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
**What the data show – verified evidence**

| Source | Key counted quantities | What they measure (scope/definition) |
|--------|-----------------------|--------------------------------------|
| **FP‑COMP‑03B donor‑derived projections** | • *shared_names* = 3992  (names that appear in both donor inventories)  <br>• *eligible_names* – conflict = 0, disjoint = 30 (names admitted by the selection grammar; no key‑conflict eligible)  <br>• *selected_names* = ["1C‑Bitrix","CentOS","DNN","Darwin","Fastly","HTTP/2"] (the six names actually tested)  <br>• *observations* = 30 (pair‑specific comparisons per engine, per comparator)  <br>• *datasets* = 30 (configurations, not extra observations)  <br>• *comparison_counts* – AB, BA, union = 0 for both Go and Python (all tested comparisons matched)  <br>• *baseline_positive_matches* = 12/12 trials for each engine (independent donor detection on its own positive input)  <br>• *baseline_negative_matches* = 0/24 trials (independent donor detection on absent/negative input) | The “shared” count is the denominator that both inventories have in common. “eligible” counts only those shared names that survive the selection rule (here, none conflict, 30 are disjoint). “selected_names” are the concrete name pairs that were actually compared. “observations” is the number of per‑pair truth‑checks each engine performed; a zero in *comparison_counts* means every such check produced matching presence outcomes. Baselines give the independent detection rates for each engine on its own positive/negative fixtures. |
| **FP‑COMP‑02 native control results** | • *observations* = 180 (per‑engine, per‑comparator; 90 per engine if split, but the report treats 180 as the total denominator)  <br>• *counts* per engine (Go, Python):  – *compatible_union_presence* = 0  <br>– *scalar_AB_presence* = 36  <br>– *scalar_BA_presence* = 36  <br>– *version_union_presence* = 0  <br>– *version_union_raw_outputs* = 30  <br>• *positive_cases* = ["scalar","version"] | The denominator *observations* applies separately to each engine and each comparator. “scalar_AB_presence” = 36 means that in 36 of the 90 scalar‑AB tests the composed output’s presence differed from the union of the two independent donor outputs; the same number holds for “scalar_BA_presence” (order‑reversed merge). “version_union_raw_outputs” = 30 means 30 version‑union tests produced a raw‑output mismatch (even when presence agreed). All other counts are zero, i.e., no “compatible union” case was observed. |
| **Provenance & merge‑source verification** | • Pins & digests for both experiments (FP‑COMP‑02 run_id 50071494158, FP‑COMP‑03B run_id 50075567450)  <br>• Merge‑source file: *src/wappalyzer_pure/sync_data.py* at revision 130567cdf369087c6bd75a641795341f37eb678e, sha256 = 4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d  <br>• Collected span 563‑597 of that file (the `_merge_normalized_value` function) and its citation *c2e28df1fd413a797e76cc9f* was validated as pointing to the exact delivered text. | The provenance record guarantees that the experiment used the exact source file and revision shown. The citation validation confirms the span is present and unchanged, but it does **not** attest that the merge logic itself is correct or that the detector’s conclusions follow from it. |
| **Counter‑example witnesses (scalar & version)** | *Scalar* – Go & Python each show AB/BA discrepancies: <br> AB: A‑output empty, B‑output contains “Fixture”, actual composed output empty, observed header *x‑mode*: ["b"]; BA: A contains “Fixture”, B empty, actual empty, observed *x‑mode*: ["a"]. <br>*Version* – Go & Python each show A = ["Fixture:1.2"], B = ["Fixture:2.3"], actual = ["Fixture:1.2"], observation includes body “beta‑marker” and header *x‑a*: ["yes"]. | These witnesses are the concrete observations that produced the non‑zero counts in the control set. They demonstrate that, for the scalar merge, the order of arguments (A‑first vs B‑first) changes which donor’s names survive in the composed output, and for the version case the composed output retains only the first donor’s version tag while still emitting a “beta‑marker” body. |

---

### (1) Shared, eligible, selected & observation counts & meaning

- **Shared names**: 3992 names appear in both donor inventories.  
- **Eligible names**: The selection grammar admitted 0 conflicting keys and 30 disjoint names; no key‑conflict was eligible, so the rule effectively narrowed the test set to the 6 *selected_names*.  
- **Selected names & observations**: The six names were each compared in 30 pair‑wise observations (one per configuration). In every such comparison the Go and Python engines reported *matching* presence (AB, BA, union all zero), meaning the composed output’s presence agreed with the reference (union of the two independent donor outputs).  
- **Baseline independent detections**: Each engine independently identified 12 positives out of 12 positive trials and 0 negatives out of 24 negative trials, establishing the engines’ own detection rates on isolated fixtures.  

**Interpretation**: The zero *comparison_counts* indicate that, within the synthetic observation set, the composed (merged) header projections never diverged from the union of the two independent donor projections. The baseline numbers show each engine can reliably detect its own positive signatures, but they do not prove that composition preserves those signatures in all realistic settings.

**Unknowns**: Effect of real‑world header interactions, conflict‑resolution policies, or differing donor‑rule versions outside the synthetic fixture set.

---

### (2) Control comparison counts with denominators

- **Denominator**: 180 observations per engine/comparator (the total number of test runs in FP‑COMP‑02).  
- **Go engine**:  
  - *compatible_union_presence*: 0 (no test produced a “compatible union” outcome)  
  - *scalar_AB_presence*: 36 (36/180 scalar‑AB tests showed a presence mismatch)  
  - *scalar_BA_presence*: 36 (36/180 scalar‑BA tests showed a presence mismatch)  
  - *version_union_presence*: 0  
  - *version_union_raw_outputs*: 30 (30/180 version‑union tests produced a raw‑output mismatch)  
- **Python engine**: identical pattern (36/180 for both scalar directions, 30/180 raw‑output version mismatches).  

**Meaning**: The scalar merge’s argument order matters: in one third of the tests the composed presence differed from the union of the two independent donors. The version‑union raw‑output count shows that even when presence agreed, the exact emitted name/version set could diverge. All other counts are zero, i.e., no “compatible union” case was observed.

**Interpretation**: Scalar merges are *not* universally presence‑preserving; the order of merging A and B can flip which donor’s signatures survive. Version‑union raw‑output mismatches indicate that presence agreement does not guarantee exact output identity.

**Unknowns**: Whether the 36 mismatches stem from the synthetic fixture design, from rule‑conflict handling, or from genuine differences in how the two engines compose rules.

---

### (3) Both scalar merge directions & version witness, distinguishing independent vs composed outputs

- **Scalar AB**: A is the first argument, B the second. The witnesses (from the counter‑example) show that when A is empty and B contains “Fixture”, the composed output is empty and the observed header *x‑mode* records “b”. Reversing the order (BA) flips which donor’s header is recorded (“a”). Thus the scalar merge is order‑sensitive.  
- **Scalar BA**: Symmetric to AB; the composed output reflects the *second* donor’s presence when it is non‑empty, and the first donor’s presence otherwise.  
- **Version witness**: In both Go and Python the version‑union test keeps the first donor’s version tag (e.g., “Fixture:1.2”) while still emitting a “beta‑marker” body. The composed output therefore retains only the leading donor’s version information, discarding the second donor’s version.  

**Independent vs composed outputs**:  
- *Independent* outputs are the raw detector signals from each donor alone (A or B).  
- *Composed* output is the result of the merge function applied to those independent signals. The witnesses demonstrate that composition can suppress, preserve, or reorder information depending on merge direction and version handling.

**Key take‑away**: Scalar merges are not neutral; they actively choose which donor’s data surface, and version metadata is collapsed to the first donor’s tag.

---

### (4) Pinned merge policy & citation/provenance status

- **Pinned merge implementation**: The exact recursive merge routine lives in *src/wappalyzer_pure/sync_data.py* (lines 563‑597). The function `_merge_normalized_value` handles mappings, lists, and scalar fall‑backs as described in the collected span.  
- **Citation**: Reference *c2e28df1fd413a797e76cc9f* resolves to the verified span of that file at revision 130567cdf369087c6bd75a641795341f37eb678e, with SHA‑256 = 4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d. The citation validation confirmed the span exists and matches the receipt, but it does **not** evaluate whether the merge logic is correct or whether it preserves detector information in all cases.  
- **Provenance**: Both FP‑COMP‑02 and FP‑COMP‑03B receipts retain the same merge‑source file and revision, with full manifest and protocol hashes recorded. This guarantees that the experiments used the same code base, but provenance does not certify the functional outcome of the merge.

---

### (5) Strongest justified conclusion & experimental limits

**Conclusion (what is directly supported by the data)**  
- Within the synthetic fixture set used by FP‑COMP‑03B, the composed (merged) header projections never differed from the union of the two independent donor projections (zero *comparison_counts*).  
- Within FP‑COMP‑02, scalar merges are order‑sensitive: 36 out of 180 tests per direction produced a presence mismatch, and version‑union raw outputs mismatched in 30 tests, showing that presence agreement does **not** guarantee output identity.  
- The merge implementation is a deterministic recursive function whose exact source code is pinned and hash‑verified; the citation to the delivered span is valid.  

**Experimental limits (what the data do **not** support)**  
- The results are confined to the synthetic observations and the specific donor inventories examined; they cannot be extrapolated to real‑world web traffic, arbitrary rule sets, or different donor configurations.  
- Zero mismatches in FP‑COMP‑03B do **not** prove that fingerprint composition universally preserves detector information; they only demonstrate that, for the tested subset, presence matched.  
- The control counts reveal mismatches, but the underlying cause (synthetic fixture design, rule conflict handling, engine differences) is not determined by the current evidence.  
- Provenance and citation verify the code used, but they do **not** constitute a formal proof of correctness or of the preservation property.  

**Overall assessment**: The evidence shows that fingerprint composition can preserve detector *presence* for the particular synthetic projections tested (FP‑COMP‑03B), but it also demonstrates that scalar merges are not universally presence‑preserving (FP‑COMP‑02). The strongest justified statement is that, under the exact pinned merge implementation and the observed synthetic fixtures, composition sometimes preserves and sometimes discards detector information, with the direction of the merge and version handling being the critical factors. Any claim of universal preservation would exceed the verified scope.
````
