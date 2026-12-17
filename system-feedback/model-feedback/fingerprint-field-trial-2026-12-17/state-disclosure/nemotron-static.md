# nvidia/nemotron-3.5-lightning:free / static

Original visible model answer, not accepted scientific synthesis.

````text
**What the data show**

| Source | What was measured | Key numbers |
|--------|-------------------|-------------|
| **FP‑COMP‑03B (donor‑derived header projections)** | Eligible names (those that could be selected) and the subset that were actually selected after the “single‑header rule” projection. | • Eligible: 3992 names, of which 30 were *disjoint* and **0** were *conflict*.<br>• Selected (the six frameworks the projection kept): **1C‑Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2**.<br>• Observations / datasets used for the projection: 30 each. |
| **FP‑COMP‑02 (native scalar & version controls)** | Presence of scalar‑type and version‑type mismatches across two passive engines (Go and Python) on a synthetic fixture set. | • 180 total observations (90 per engine).<br>• Scalar mismatches: **36** AB‑direction and **36** BA‑direction for each engine.<br>• Version‑union raw outputs: **30** per engine.<br>• The control summary flags **positive cases** for both *scalar* and *version*. |
| **Provenance & merge source** | Verified artifact receipts, protocol hashes, and the exact recursive‑merge implementation that was collected. | • Both FP‑COMP‑03B and FP‑COMP‑02 trace back to the same merge‑source file `src/wappalyzer_pure/sync_data.py` (revision `130567cdf369087c6bd75a641795341f37eb678e`, SHA‑256 `4442c6489e…`).<br>• The collected range evidence ID is `7166384f07f99fd10e14bd2426ee7784`; the delivered span is `c2e28df1fd413a797e76cc9f`. |
| **Exact witnesses (counter‑examples)** | The concrete detector outputs that produced the positive discrepancy cases. | **Scalar case** – each engine shows a direction‑specific “Fixture” header: <br>• Go AB: B receives `x‑mode: ["b"]`, actual output empty.<br>• Go BA: A receives `x‑mode: ["a"]`, actual output empty.<br>• Python mirrors the same pattern (identical `x‑mode` values).<br><br>**Version case** – both engines observe a version‑tagged fixture: <br>• A = `Fixture:1.2`, B = `Fixture:2.3`; the *actual* retained output is `Fixture:1.2`.<br>• Observation body contains a beta‑marker, and the header `x‑a: ["yes"]` is present. |

**Interpretation – what can be said**

1. **Compatible fingerprint composition (FP‑COMP‑03B) does not automatically preserve detector information.**  
   The donor‑derived projection selects only six frameworks from a pool of 3992 eligible names; the other 3986 are dropped. The zero‑conflict count simply means that, within this synthetic header set, no key appeared in both primary and secondary fingerprints in a way that forced a merge conflict. It does **not** guarantee that the surviving detectors (the six selected frameworks) behave the same way in a real‑world browser or that all detector signals are retained.

2. **Native control experiments reveal concrete mismatches.**  
   - *Scalar* mismatches appear in **both** Go and Python engines on **36** AB and **36** BA observations each. The witness data show that the “Fixture” marker ends up on one side only, with the other side’s output empty – a clear sign that scalar‑type fingerprint fields are not symmetrically merged.  
   - *Version* raw outputs differ: each engine reports **30** version‑union raw outputs, and the version‑case witnesses demonstrate that the merged result keeps only one of the two version tags (`Fixture:1.2` vs `Fixture:2.3`) while the other is dropped. The observed body (`beta‑marker`) and header (`x‑a: ["yes"])` are present in the retained output, but the *other* version’s information is lost.

3. **The merge source itself (`sync_data.py`) is verified and its span is recorded** (`c2e28df1fd413a797e76cc9f`). The recursive merge logic normalises mappings and deduplicates list items, but the observed discrepancies arise from the *semantics* of the fingerprint fields (scalar vs version) rather than a bug in the merge code.

4. **Limits of the evidence**  
   - All observations are on **synthetic fixtures**, not on real web sites or live browsers.  
   - The control scope explicitly excludes browser, real‑site, confidence, or relationship‑equivalence claims.  
   - Empty conflict strata (the 0‑conflict count in FP‑COMP‑03B) are *not* taken as proof that fingerprint composition always preserves detector data; they merely reflect the particular synthetic header set used.  
   - No new experiments were dispatched; the answer rests solely on the existing verified artifacts.

**Strongest justified conclusion**

> When fingerprints are composed using the FP‑COMP‑03B single‑header rule, the projection preserves only a small, disjoint subset of the original fingerprints (six out of 3992 eligible names). In the native passive‑engine controls (FP‑COMP‑02), both scalar‑type and version‑type mismatches are systematically observed: scalar merges lose one side’s value in roughly one‑third of the observations, and version merges retain only a single version tag while discarding the other. The concrete witnesses confirm that *compatible* fingerprint composition does **not** guarantee that all detector information is retained; some detector signals are inevitably dropped or altered during the merge. The conclusion is limited to the synthetic fixture context and the verified merge provenance; it does not extend to real‑world sites or to claims of full detector equivalence.  

---  

**What was not observed / what remains uncertain**

- We have no data on how these merges behave on actual browser / site traffic; the “real‑site accuracy” claim cannot be supported by the available artifacts.  
- The zero‑conflict count in FP‑COMP‑03B reflects only the particular synthetic header set; it is *not* evidence that conflicts never arise in practice.  
- The version‑case witnesses show a single retained version (`Fixture:1.2`) but we cannot say whether the discarded version (`Fixture:2.3`) would be materially different for a detector’s downstream logic outside this test harness.  

These limits are explicitly stated in the provenance and control‑report scopes, and they should be kept in mind when extrapolating the findings beyond the synthetic test environment.
````
