# nvidia/nemotron-3.5-lightning:free / state

Original visible model answer, not accepted scientific synthesis.

````text
**What the data show**

| Source | What was measured | Key numbers |
|--------|-------------------|-------------|
| **FP‑COMP‑03B (donor‑derived fingerprint composition)** | Projections of header‑matching across 30 synthetic observations using a single‑header rule. | • 3992 shared names observed<br>• Eligible names: 0 conflicts, 30 disjoint observations<br>• 6 names were finally selected (e.g., “1C‑Bitrix”, “CentOS”, “DNN”, “Darwin”, “Fastly”, “HTTP/2”)<br>• All comparison counts (Go & Python) are zero – no AB/BA differences were recorded. |
| **FP‑COMP‑02 (native scalar & version controls)** | Passive detector outputs on 180 synthetic fixture observations, using the native Go and Python engines. | • Observations: 180 (90 per engine)<br>• Scalar mismatches: 36 AB + 36 BA presences per engine (72 total per engine)<br>• Version‑level raw‑output mismatches: 30 union‑raw‑outputs per engine<br>• The control summary flags two positive discrepancy cases: **scalar** and **version**. |
| **Provenance & merge source** | Verified experiment receipts, protocol hashes, and the pinned recursive‑merge implementation that underlies the composition. | • Experiment pins: `02` `a7f4e369b4576fc44455c2706d907dba47af5842`, `03` `838f846c2e4627212038ca15865b96986a603ce6`<br>• Merge source (single file) – `src/wappalyzer_pure/sync_data.py` at revision `130567cdf369087c6bd75a641795341f37eb678e` (SHA‑256 `4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d`).<br>• The merge function walks mappings recursively, concatenates lists with deduplication, and falls back to the primary value when the secondary is `None`/empty. |
| **Exact witnesses (observed outputs)** | Concrete detector outputs from the two positive‑case inspections. | **Scalar case** – Go & Python:<br> - `AB`: fixture B appears, fixture A absent; observed header `x‑mode: [\"b\"]` (id 8).<br> - `BA`: fixture A appears, fixture B absent; observed header `x‑mode: [\"a\"]` (id 4).<br>**Version case** – Go & Python:<br> - Both engines output the same fixture labels `["Fixture:1.2", "Fixture:2.3"]` and the same raw observation body `beta‑marker` with header `x‑a: [\"yes\"]` (id 62). |

**What can be concluded (and what cannot)**  

*Compatible fingerprint composition (FP‑COMP‑03B) does **not create same‑key conflicts** on the synthetic donor set: zero eligible conflicts were reported, and the 30 disjoint observations were reduced to a small, non‑conflicting selection of six names. In that limited sense, the composition preserves the *absence* of contradictory header keys.*

*However, the native‑control experiment (FP‑COMP‑02) demonstrates that the same composition does **not guarantee exact scalar or version output preservation**. The scalar‑case witnesses show that merging can flip which fixture is “present” (Go/Python both report `x‑mode: ["a"]` or `["b"]` depending on merge direction), and the version‑case witnesses confirm that raw detector bodies and headers can differ (30 raw‑output mismatches per engine). These discrepancies are observed in both the Go and Python passive engines, using the same pinned merge implementation.*

*Therefore the strongest justified conclusion is:*  

> **FP‑COMP‑03B eliminates same‑key conflicts, but FP‑COMP‑02 reveals scalar and version‑level mismatches in both native engines. Compatible fingerprint composition therefore preserves detector *information* only insofar as it avoids key‑level clashes; it does **not** guarantee that the merged fingerprint will reproduce the original scalar or version‑specific detector outputs.*

**Limits of the evidence**

* All observations are confined to synthetic fixture datasets; no real‑world sites or full donor records are involved.  
* The eligible‑selected counts (30 disjoint → 6 selected) and mismatch numbers (36 scalar per direction, 30 version raw‑outputs) apply only to the tested synthetic scope.  
* Empty conflict strata (zero conflicts in FP‑COMP‑03B) are *not* proof of universal compatibility; they merely reflect the particular synthetic set used.  
* Provenance and merge‑source hashes are verified, yet the merge implementation is partial (only one file inspected) and its behavior on arbitrary real data has not been examined.  
* No claim is made about accuracy on live sites, confidence metrics, or relationship equivalence beyond the synthetic scope.

In short, the data support a **partial** preservation claim: compatible fingerprint composition can be arranged to avoid key conflicts, but it does not safeguard the exact scalar or version detector outputs, as concrete witnesses from both Go and Python engines demonstrate real discrepancies.
````
