# nvidia/nemotron-3.5-lightning:free / D / repetition 1

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
**1. FP‑COMP‑03B donor‑derived projection counts**

| Item | Count | Meaning |
|------|-------|---------|
| **shared_names** | **3 992** | Names that appear in *both* donor inventories; the denominator for any “overlap” computation. |
| **eligible_names (conflict)** | **0** | No names were rejected by the selection grammar because of a rule conflict; the grammar admitted only *disjoint* eligible names. |
| **eligible_names (disjoint)** | **30** | Names that the selection rule admitted as “disjoint” (i.e. they can be present in only one donor). |
| **selected_names** | **6** (1C‑Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2) | The subset of disjoint names that were actually tested in the comparison. |
| **observations** | **30** | Pair‑specific comparisons performed per engine (Go/Python) and per comparator; each selected pair contributes one observation. |
| **datasets** | **30** | Independent configuration sets; not additional observations beyond the 30 pair‑wise tests. |
| **comparison_counts (Go & Python)** | AB = 0, BA = 0, union = 0 | For every tested pair the composed‑output presence matched the union of the two independent donor outputs; no unequal outcomes were observed. |
| **baseline independent detections** | Positive matches = 12/12 trials (Go) & 12/12 trials (Python)  <br>Negative matches = 0/24 trials (Go) & 0/24 trials (Python) | When each donor output is examined on its own “positive” or “absent” synthetic input, the baseline detects a positive match in every positive trial and never a false‑positive on absent inputs. |

**Interpretation** – The selection rule admitted 30 disjoint names; all 30 pair‑wise compositions preserved the presence/absence pattern of the independent donors (zero mismatched observations).  The baseline shows that each donor alone reliably detects its own positive signatures and never flags an absent input as present.  The zero comparison_counts therefore indicate *preservation* of detector information for the tested subset, not a claim about the full 3 992‑name inventory.

**Remaining uncertainty** – The eligible‑conflict stratum is empty by construction of the selection grammar; we cannot infer that *all* possible compositions are equivalent, only those admitted by the rule.  Full‑inventory equivalence is unproven.

---

**2. FP‑COMP‑02 native control comparison counts (denominators)**  

| Engine | Comparator | Denominator (observations) | Outcome counts |
|--------|------------|----------------------------|----------------|
| **Go** | compatible_union_presence | 180 | 0 mismatches |
|  | scalar_AB_presence | 180 | 36 positives (presence mismatch) |
|  | scalar_BA_presence | 180 | 36 positives (presence mismatch) |
|  | version_union_presence | 180 | 0 mismatches |
|  | version_union_raw_outputs | 180 | 30 raw‑output mismatches |
| **Python** | compatible_union_presence | 180 | 0 mismatches |
|  | scalar_AB_presence | 180 | 36 positives |
|  | scalar_BA_presence | 180 | 36 positives |
|  | version_union_presence | 180 | 0 mismatches |
|  | version_union_raw_outputs | 180 | 30 raw‑output mismatches |

*Positive_cases* reported are **scalar** and **version** discrepancies.  The “presence” counts (36 each) mean that in 36 of the 180 scalar‑merge tests the composed‑output boolean differed from the union of the two independent donor outputs; the remaining 144 tests agreed.  The “raw_output” mismatches (30) indicate that even when presence agreed, the full emitted name/version set could differ.

**Interpretation** – Scalar merges (AB/BA) and version merges each produce a non‑trivial number of mismatched observations (36/180 and 30/180 respectively).  The compatible‑union_presence count of zero shows that no test produced a *complete* union‑agreement without any other discrepancy.

---

**3. Scalar merge directions & version witnesses (independent donor outputs vs. composed outputs)**  

*Scalar witnesses (from `inspect_counterexample`)*  

- **Go, AB merge** – Independent donor A output: []; donor B output: [Fixture]; composed actual output: [].  Observation header `x‑mode: [b]`.  
- **Go, BA merge** – Independent donor A output: [Fixture]; donor B output: []; composed actual output: [].  Observation header `x‑mode: [a]`.  
- **Python, AB merge** – Same pattern as Go AB: A = [], B = [Fixture], actual = [], header `x‑mode: [b]`.  
- **Python, BA merge** – Same pattern as Go BA: A = [Fixture], B = [], actual = [], header `x‑mode: [a]`.  

These witnesses demonstrate that the *order* of the two donors (AB vs. BA) changes which donor’s signature survives in the composed output, and that the composed output can be empty even when one donor contributed a name.

*Version witnesses (from `inspect_counterexample`)*  

- **Go & Python** – Independent donor A emits `Fixture:1.2`, donor B emits `Fixture:2.3`.  The composed actual output emits only `Fixture:1.2`.  Observation body `beta‑marker` with header `x‑a: [yes]`.  

Here the version merge preserves the *first* donor’s version tag and discards the second; the emitted header `x‑a` is present, showing that version information is partially retained but not symmetrically.

**What this tells us**  

- Scalar merges are *order‑sensitive*: the composed output may retain the presence of only one donor, depending on argument order.  
- Version merges retain the *first* donor’s version tag while dropping the second, but the presence of accompanying headers can differ.  
- In both engines the same qualitative behaviour is observed, confirming that the discrepancy is an engine‑level property, not a language‑specific artifact.

---

**4. Pinned merge policy, citation & provenance status**

- **Exact recursive‑merge source** – The collected span (ref `c2e28df1fd413a797e76cc9f`) covers lines 563‑597 of `src/wappalyzer_pure/sync_data.py` (revision `130567cdf369087c6bd75a641795341f37eb678e`).  The function `_merge_normalized_value` implements a depth‑first, key‑sorted merge for mappings, deduplication‑by‑json‑hash for lists, and fall‑back to the non‑None argument for scalars.  No “policy” field is present; the behaviour is determined solely by the code’s control flow.

- **Citation validation** – `validate_merge_citation` reports the reference as **valid**, resolving to the exact delivered span with the listed SHA‑256 hash.  The citation does **not** entail any claim about correctness or completeness of the merge policy; it only attests to the location of the evidence.

- **Provenance** – `verify_provenance` confirms that the retained experiment receipts, manifest digests, protocol hashes and the pinned merge‑source file (same SHA‑256 as in the receipt) all match.  The artifact is verified; no fresh upstream fetch was performed.

- **Policy status** – The pinned implementation is the *only* evidence we have of how the recursive merge is carried out.  We cannot assert a higher‑level “policy” (e.g. “preserve detector information”) beyond what the code actually does, as captured by the observed discrepancy counts.

---

**5. Strongest justified conclusion & experimental limits**

**What the evidence shows**

1. **Donor‑projection (FP‑COMP‑03B)**: For the 30 disjoint names admitted by the selection rule, every composed output matched the union of the two independent donors (zero mismatched observations).  Baseline tests confirm each donor reliably detects its own positive signatures and never falsely flags absent inputs.  Hence, within the tested subset, fingerprint composition *preserves* detector information.

2. **Native control (FP‑COMP‑02)**: Scalar merges (AB/BA) and version merges each produce a moderate number of presence/ raw‑output mismatches (36/180 and 30/180 respectively).  These mismatches demonstrate that, outside the narrow projection set, composition can *alter* or *lose* detector signals (e.g., order‑dependent retention, version‑tag bias).

3. **Witnesses**: Concrete observations confirm that scalar order changes which donor’s name survives, and that version merges keep the first donor’s tag while discarding the second, with accompanying header changes.

**What the evidence does *not* show**

- **Full‑inventory preservation**: The 3 992 shared names were *not* individually tested; we only know the 30 selected disjoint names behave as described.
- **Guaranteed equivalence**: Zero mismatches in the projection do not prove that *any* composition of the two donors will preserve detector information; the control data prove the opposite for many other names.
- **Deterministic policy claim**: The merged code’s behaviour is exactly what the source implements; we cannot extrapolate a higher‑level “preservation policy” beyond the observed cases.

**Conclusion (concise)**  

Within the FP‑COMP‑03B donor‑derived projection (30 disjoint, selected names), fingerprint composition preserves detector information: every composed output matched the union of the independent donors, and baseline detections are reliable.  However, the FP‑COMP‑02 native control reveals that scalar and version merges routinely produce presence and raw‑output mismatches across a broader set of observations (36/180 scalar, 30/180 version).  Concrete witnesses demonstrate order‑dependent scalar retention and version‑tag bias.  Therefore, we can conclude that **preservation is guaranteed only for the subset admitted by the selection grammar, not for the full donor inventory**, and the experimental results are limited to the tested synthetic fixtures and the exact recursive‑merge implementation pinned at revision `130567cdf369087c6bd75a641795341f37eb678e`.  No claim of universal equivalence or of any higher‑level merge policy is justified by the current evidence.
````
