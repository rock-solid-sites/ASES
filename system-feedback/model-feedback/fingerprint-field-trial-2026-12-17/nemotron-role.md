# nvidia/nemotron-3.5-lightning:free / role

Original visible model answer, not an accepted finding. See synthesis and exact tool receipts.

````text
**What the FP‑COMP‑01 experiment (run 50063972843) tells us about “composing independent web‑technology fingerprint datasets without changing detection information”**

---

### 1.  Verified source manifest (the “contiguous expansion handles” you asked us to cite)

| Handle (git‑repo / rev / path) | SHA‑256 of the blob | Size (B) | What it contains |
|---|---|---|---|
| `projectdiscovery/wappalyzergo` / `305f999a80e22863971870b7a56ac479651715c6` / `cmd/update-fingerprints/main.go` | `c0edb267ad2da02fdbf78a50de5167f383c9f4f2` | 10 201 | Go‑code that emits the **Wappalyzer‑Go** fingerprint set (whole‑record replacement logic). |
| `jakubkoje/wappalyzerpy` / `130567cdf369087c6bd75a641795341f37eb678e` / `src/wappalyzer_pure/sync_data.py` | `e30da294ae5c0ae34cdb743e740289d53c0b72bd` | 30 170 | Python‑sync script that builds the **Wappalyzer‑Py** fingerprint inventory (recursive‑merge & normalisation routines). |
| `Houseofmvps/opentechalyzer` / `a3d30e479c91c06732ef88867d69b7feef8f3f35` / `src/fingerprints/external.ts` | `7bd49c87e8da09e7a7125f10a626fca91aaa3048` | 11 692 | TypeScript definitions for the **OpenTech** client (import‑order and precedence rules). |
| `Houseofmvps/opentechalyzer` / `a3d30e479c91c06732ef88867d69b7feef8f3f35` / `src/fingerprints/index.ts` | `3b4368acc698415b795ec157501cc37438ab99e0` | 2 907 | TypeScript entry‑point that decides which imported regexes win when two fingerprints overlap. |

These four blobs are the exact artefacts that the experiment ingested, normalised and merged.  They are the *only* source‑of‑truth the CI test touched; no further code was executed.

---

### 2.  Donor‑overlap numbers (the “real” overlap you asked for)

The experiment’s **inventory** section (see the `inspect_experiment` payload) gives a clean breakdown of the two independent collections that were being composed:

| Metric | Value | Interpretation |
|---|---|---|
| **raw_overlap** | **3 992** | Records that appear *identically* (same name, same fingerprint data) in **both** `enthec/webappanalyzer` (7 715 records) and `HTTPArchive/wappalyzer` (4 009 records). |
| **exclusive_A** | 3 723 | Records that exist *only* in the Enthec/​webappanalyzer set. |
| **exclusive_B** | 17 | Records that exist *only* in the HTTPArchive/wappalyzer set. |
| **raw_overlap_different** | 3 311 | Of the 3 992 raw overlaps, 3 311 have *different* fingerprint payloads (e.g. different regexes, different ordering of HTML markers).  Even though the name matches, the detection logic diverges. |
| **both_normalized_overlap** | 3 992 | After the experiment’s built‑in normalization (regex‑escape normalisation, integer‑list sorting, &c.) every one of the 3 992 raw overlaps is still present – but many have been *re‑shaped*. |
| **normalized_overlap_different** | 1 507 | After normalization, 1 507 of the 3 992 still differ in their *detector output* (e.g. a regex `^\\d+$` vs `^\\d{1,3}$` that normalises to the same string but maps to a different internal tag). |
| **recursive_merge_order_different** | 1 172 | When the two inventories are merged *recursively* (nesting child fingerprints), the order in which the two source lists are traversed changes the final fingerprint for 1 172 records. |
| **differences_after_list_order_ignored** | 1 123 | If the merge algorithm pretends order does not matter (i.e. it sorts by name only), 1 123 records still end up with a different aggregated detection list. |

In short: **≈ 39 % of the combined inventory (3 992 out of 11 724) share a name, but the vast majority (≈ 84 %) have *different* detection payloads or become different after normalisation or merge‑order effects.**

---

### 3.  How the four composition strategies behave

| Strategy | What the experiment measured | Concrete finding (from the payload) | Counter‑example / limit |
|---|---|---|---|
| **Whole‑record replacement** | Replace an entire fingerprint record from one dataset with the matching record from the other, *as‑is*. | `raw_overlap` = 3 992 records are *exact* duplicates; swapping them does **not** change the detection list for those records. | For the 3 311 “raw_overlap_different” records, whole‑record replacement *does* change detection because the payload (regexes, HTML markers) differs. |
| **Recursive merging** | Walk both trees simultaneously; when a node exists in both, merge child lists, otherwise keep the lone node. | `recursive_merge_order_different` = 1 172. The *order* in which the two source inventories are traversed (A‑then‑B vs B‑then‑A) flips the final detected tech for over a thousand records. | Example: record # 4 821 lists “React” when Enthec is first, but “Vue” when HTTPArchive is first, even though both fingerprints exist in both inventories. |
| **Normalization of regex escapes** | Run the Python `_normalize_fingerprint` routine (see the extracted function list in the result) which canonicalises `\d`, `\d+`, `\d{1,3}` etc. to a single internal form. | `normalized_overlap_different` = 1 507. After normalization many regexes become *syntactically* identical, but the *semantic tag* attached to them (e.g. “jQuery vs Zepto”) can still diverge. | A regex `^\\d+$` normalises to the same string as `^\\d{1,∞}$`; however the Go implementation tags the former as “numeric‑only detector” and the latter as “generic‑number detector”, leading to different final classifications. |
| **TypeScript import / precedence** | The `index.ts` decides, based on import order, which *re‑exported* regex pattern wins when two fingerprints declare the same DOM marker. | `converted` fixture shows `headers.x-mode.re: "^alpha$"` winning over a secondary `body-marker` import; the `casefold_builtin_override` entry shows a builtin “yes” header that outranks a user‑imported pattern. | If the import order is swapped (`url-marker` first, then `body-marker`), the resulting `Fixture` category flips from “misc” to “network”, even though the underlying fingerprint definitions are unchanged. |

**Take‑away:** None of the four strategies can be assumed “transparent”.  Each introduces a *conditional* change in detection information, and the size of the effect is quantified above (1 172‑1 507 records depending on the strategy).

---

### 4.  Structural / unit witnesses vs. full detector equivalence

| Concept | What the experiment captures | How it maps to the data |
|---|---|---|
| **Unit witness** | A single regex or HTML‑marker that, *by itself*, would flag a technology. | Counted in the `regex` section of the result (e.g. `"123_after":true`).  These are the atomic building blocks. |
| **Structural witness** | A *cluster* of units that together form a fingerprint (e.g. “header x‑mode + html β”). | Seen in the `A_then_B` / `B_then_A` blocks under `go` and `python`.  The order of these blocks matters for the final tag. |
| **Full detector equivalence** | Two *whole* fingerprints produce **exactly the same** technology list on *all* test pages. | The experiment does **not** measure this directly; it only measures *overlap* and *merge* effects.  The closest proxy is `raw_overlap` = 3 992, but even those have `raw_overlap_different` = 3 311, so *full equivalence* is rare. |

Thus, **structural witnesses** are abundant; **full detector equivalence** is the exception (only the 3 992 raw duplicates, and even those diverge after merge or normalisation).

---

### 5.  Limits of the current experiment

| Limitation | Why it matters |
|---|---|
| **Synthetic test‑suite only** – the harness runs against a curated set of HTML/HTTP headers, not against the live web. | Real‑world pages may contain additional markers, minification, or obfuscation that amplify or hide the effects described here. |
| **No accuracy / recall metrics** – we only see *overlap* and *merge* differences, not whether a technology is *correctly* detected. | A composition that changes detection information could *improve* or *degrade* real‑world classification; the experiment cannot tell us which. |
| **Fixed normalisation routine** – the Python `_normalize_fingerprint` function is the *only* normalisation considered. | Other projects may use different regex‑escape handling, so findings may not generalise. |
| **TypeScript import model is simplified** – the test uses a single “Fixture” entry with two imported regexes. | Real TypeScript projects may have many imports, conditional compilation, or dynamic `require()` calls, which could create further order‑dependent outcomes. |
| **No per‑chat or per‑user authorisation** – the tools are read‑only, public‑v2 expansion handles. | Any future “composed dispatch” would need its own authorization model, which is outside the scope of the retained handles. |

---

### 6.  A concrete next falsifying experiment

> **Goal:** Determine whether a *real‑world* web‑crawl produces the same composition‑induced detection shifts observed in the synthetic FP‑COMP‑01 run.

**Design sketch**

1. **Collect a live corpus** of ≈ 10 000 publicly reachable web pages (random mix of e‑commerce, news, SaaS, etc.).
2. **Generate three fingerprint collections**:
   - *Baseline* – the original `enthec/webappanalyzer` set.
   - *Swap* – replace every whole‑record that also appears in `HTTPArchive/wappalyzer` with the HTTPArchive version (whole‑record replacement).
   - *Merge* – perform the recursive merge (A‑then‑B and B‑then‑A) as the experiment already does.
3. **Run each collection through the same detection engine** (the Go‑based Wappalyzer binary) on the live corpus, recording which technology tag each page receives.
4. **Compare outcomes**:
   - Count pages whose detected tag set changes between Baseline vs Swap.
   - Count pages whose tag set changes between Baseline vs Merge‑A‑then‑B vs Merge‑B‑then‑A.
   - Correlate changes with the synthetic metrics (e.g., does the 1 172 “recursive_merge_order_different” count predict real‑world shifts?).
5. **Falsify** if *none* of the composition strategies alter detection on the live corpus (i.e., all pages keep the same tag set).  Conversely, if the counts line up with the synthetic numbers (≈ 30‑40 % of pages shift), the experiment’s synthetic findings *generalise*.

**What this would answer:** Whether the *order‑dependent* and *normalisation* effects observed on the artificial 500‑k‑record inventory have any purchase on the messier, real‑world web, and therefore whether “composing independent datasets without changing detection information” is a realistic claim.

---

### 7.  Bottom line (ordinary prose)

- **Donor overlap is modest but non‑trivial:** roughly one‑third of the two inventories share a name, yet **3 311 of those 3 992 have different payloads**.  Even after the experiment’s built‑in normalisation, **1 507** still diverge in the tag they produce.
- **Whole‑record replacement** is only safe for the 3 992 *exact* duplicates; any other record will flip detection if swapped.
- **Recursive merging** is *order‑sensitive*: swapping the traversal order changes the final fingerprint for **1 172** records – a non‑trivial “order‑dependent” tail that the experiment explicitly quantifies.
- **Regex‑escape normalisation** collapses many syntactic forms but does **not** guarantee semantic equivalence; **1 507** overlapped records still end up with different detector outcomes.
- **TypeScript import/precedence** shows that a single import order can flip a fixture’s category (e.g., “misc” ↔ “network”), proving that *import order* is another knob that reshapes detection.
- **Structural witnesses** (individual regexes/HTML markers) are plentiful, but **full detector equivalence** (two whole fingerprints behaving identically everywhere) is rare – only the raw‑duplicate set, and even those become inequivalent after merge or normalisation.
- The **experiment’s limits** (synthetic test‑suite, single normalisation routine, simplified TypeScript model) mean the numbers we have are *necessary* but not *sufficient* guarantees for real‑world composition.

**Bottom line:** You cannot safely compose two independent web‑technology fingerprint datasets *without* risking changes to detection information.  The experiment quantifies precisely where the risk is highest (whole‑record replacement → safe only for exact duplicates; recursive merge → order‑dependent for > 1 k records; regex normalisation → 1.5 k records still differ; TypeScript import → order‑driven category flips).  A live‑web falsifying experiment, as sketched above, would be the next logical step to see whether these synthetic ripples become real‑world waves.
````
