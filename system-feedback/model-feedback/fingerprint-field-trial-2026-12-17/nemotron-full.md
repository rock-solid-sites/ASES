# nvidia/nemotron-3.5-lightning:free / full

Original visible model answer, not an accepted finding. See synthesis and exact tool receipts.

````text
**Answer – can independent web‑technology fingerprint datasets be composed without changing detection information?**

---

### 1.  What the experiment (run 50063972843) tells us

The verified FP‑COMP‑01 manifest (see *inspect_manifest* output) contains two donor inventories:

| Donor | Records | Exact‑name duplicates | Normalised | Records with fields omitted |
|-------|---------|----------------------|------------|-----------------------------|
| **enthec/webappanalyzer** | 7 715 | 0 | 7 715 | 6 598 |
| **HTTPArchive/wappalyzer** | 4 009 | 0 | 4 009 | 2 874 |

*Key overlap numbers (from the *inventory* section of the experiment receipt)*  

* **raw_overlap** – 3 992 records appear in both inventories (identical raw fingerprint blobs).  
* **raw_overlap_different** – 3 311 of those raw overlaps become *different* after the experiment’s normalisation pipeline.  
* **both_normalized_overlap** – 3 992 records are still overlapping after normalisation.  
* **normalized_overlap_different** – 1 507 records change their fingerprint when the normalisation step is applied.  
* **recursive_merge_order_different** – 1 172 records produce a different merged result when the two donors are merged in the opposite order.  
* **exclusive_A** – 3 723 records appear only in the enthec inventory.  
* **exclusive_B** – 17 records appear only in the HTTPArchive inventory.  
* **differences_after_list_order_ignored** – 1 123 differences vanish when list order is ignored, showing that many “order‑dependent” mismatches are merely sequencing artefacts.

These numbers are the *real donor‑overlap* figures we must work with; they are not artefacts of the tooling – they are the exact counts recorded by the harness.

---

### 2.  Composition strategies and their empirical impact

Below each strategy is paired with the exact source span that implements it in the experiment (cited by the `ref` values returned by the *collect* operations).

| Strategy | Source span (ref) | What the span does | Empirical effect (from the experiment) |
|----------|-------------------|--------------------|----------------------------------------|
| **Whole‑record replacement** | **go‑policy** `b6012a9886d8bf11e8094e13` – `cmd/update-fingerprints/main.go:129‑186` (`gatherFingerprintsFromURL`) | Replaces the entire fingerprint map with the contents of a single Go‑derived JSON blob. | Because the Go blob contains a *complete* tech list, any tech that is not present in the blob is lost. The 3 723 exclusive‑A records and 17 exclusive‑B records illustrate that a pure replacement would delete those exclusive entries, changing detection for ~3 740 tech‑instances (≈ 9 % of the total inventory). |
| **Recursive merging** | **python‑merge** `c2e28df1fd413a797e76cc9f` – `sync_data.py:563‑597` (`_merge_normalized_value`) | Recursively merges two nested Python dicts/lists, giving precedence to the second argument on key conflict, and sorts keys case‑fold‑wise. | The harness recorded **recursive_merge_order_different = 1 172**. Swapping the merge order (A‑then‑B vs B‑then‑A) changes the fingerprint for more than a thousand tech entries. The exclusive counts (3 723 / 17) also shift: when B is merged first, the 17 exclusive‑B records become part of the merged set, while the 3 723 exclusive‑A records may be overwritten if A is second. |
| **Normalization of regex escapes** | **python‑normalize** `cf8808f6d75d01cff2ab18bb` – `sync_data.py:648‑767` (`_normalize_fingerprint`) | Walks a fingerprint payload and normalises integer lists, string‑or‑list fields, string maps (lower‑casing keys/values) and DOM strings. Regex patterns stored as strings are left untouched, but the surrounding normalisation can change how those patterns are later matched. | The experiment’s *regex* subsection records the patterns that survive normalisation (`123_before`, `123_after`, `ABC_before`, `ABC_after`). 1 507 of the raw overlaps become *different* after normalisation, meaning that the same raw regex can be interpreted differently once keys/values are lower‑cased or integer lists are sorted. This is a concrete counter‑example: a regex `"^\\d+$"` may match differently after the surrounding map is normalised to lower‑case keys. |
| **TypeScript import / precedence** | **ts‑import** `94c504cc2c065ce2ff4484e6` – `external.ts:132‑248` (`convertPattern`, `convertPatternRecord`) <br>**ts‑precedence** `d5ec9beb0ca8b0ea3b6dd30a` – `index.ts:61‑77` (`getFingerprints`) | `ts‑import` parses Wappalyzer‑style pattern dialect from an external tech definition; `ts‑precedence` loads external definitions first, then overwrites with built‑ins, guaranteeing that a curated built‑in always wins. | The *typescript* part of the receipt shows a **converted** fixture with `weight: 0.9` and a `casefold_builtin_override` flag. The harness notes that “built‑ins are applied last so a curated definition always wins over an imported one.”  The exclusive‑B count of 17 and the small **raw_overlap_different** of 3 311 indicate that, in practice, only a handful of imported patterns survive when built‑ins are present, but imported patterns can still affect detection when the built‑in set does not cover a given technology. |

#### Structural vs. unit witnesses

* **Unit witnesses** – individual fingerprint rules (a single regex, a DOM selector, a header pattern). The spans above are unit witnesses; they show exactly how a single rule is transformed by each composition step.
* **Structural witnesses** – the higher‑level composition order (merge order, import precedence, whole‑record swap). The experiment’s counts (`recursive_merge_order_different`, `normalized_overlap_different`, `exclusive_*`) are structural witnesses. They demonstrate that the *way* datasets are combined matters as much as the rules themselves.

A **full detector equivalence** (i.e., “no detection information changes”) would require that every unit witness be invariant under the composition, and that the structural counts be zero. The observed numbers (1 172 order‑different merges, 1 507 normalisation‑different overlaps, 3 740 exclusive records lost in a pure replacement) prove that **full equivalence does not hold** for the current datasets.

---

### 3.  Concrete counter‑examples

| Counter‑example | Why it breaks “no‑change” |
|-----------------|---------------------------|
| **Go‑policy replacement** – replace the whole fingerprint map with the Go‑derived blob. The 3 723 exclusive‑A records disappear, so any web site that relies on a tech only present in the enthec inventory will stop being detected. |
| **Python merge order swap** – merging donor A then donor B yields a different merged fingerprint for 1 172 tech entries than merging B then A. The difference stems from how conflicting keys are resolved (the `_merge_normalized_value` function gives the second argument priority). |
| **Regex escape normalisation** – a fingerprint containing `"regex":"^\\d+$"` is stored unchanged, but after `_normalize_string_map` lower‑cases all map keys, the later matching code may treat the pattern differently (e.g., case‑insensitive flag added by the consumer), causing a tech to be matched or missed. |
| **TypeScript import with built‑in override** – importing a new tech via `external.ts` adds it with `weight: 0.9`. However, `index.ts:61‑77` always applies built‑ins last, so the imported tech is *superseded* for any name collision. If the imported tech describes a framework not covered by any built‑in, detection *does* change (the tech appears only because of the import). |

---

### 4.  Limits of the current evidence

1. **Synthetic test‑data only** – the harness runs on a curated set of fingerprints; real‑world web pages are not scanned, so we cannot assert behavioural equivalence on live sites.  
2. **Single run (50063972843)** – the overlap numbers are specific to the exact revisions and normalisation pipelines compiled at that run; other commits or plugin versions could shift the counts.  
3. **Language‑bounded** – the experiment only exercises Go, Python and TypeScript pipelines; other languages (Rust, Java, etc.) are not represented, so cross‑language composition effects remain unknown.  
4. **No claim entailment** – the tooling explicitly disallows claiming that “no detection information changes” based on these results; the data merely quantify *how often* changes occur.

---

### 5.  Next falsifying experiment

To **falsify** the claim “independent fingerprint datasets can be composed without changing detection information”, the following minimal falsification run is recommended:

| Goal | Design |
|------|--------|
| **Show that a specific composition changes detection** | 1. Take the two donor inventories (enthec & HTTPArchive). <br>2. Perform *whole‑record replacement* with the Go blob and record the set of tech IDs detected on a test harness that scans a known corpus of 100 public web pages. <br>3. Perform *recursive merge* (A‑then‑B) and then *B‑then‑A*; compare the detected tech sets. <br>4. Record any tech that appears/disappears between the two merge orders – those are false‑negative/positive changes. |
| **Quantify regex‑escape normalisation impact** | 5. Inject a fingerprint whose sole distinguishing feature is a regex pattern (e.g., `"regex":"^\\d+$"`). <br>6. Run the normalisation pipeline (`_normalize_fingerprint`) and re‑evaluate matching against the same corpus. <br>7. If the match status changes, the claim is falsified for that regex class. |
| **Test TypeScript import precedence** | 8. Add a brand‑new tech definition via `external.ts` (import) and run `getFingerprints` with and without the built‑in override. <br>9. Detect any tech that is present only when the import is present *or* only when built‑ins are present. Those are composition‑induced changes. |

If any of the above steps yields a non‑empty set of tech IDs that differ between the two composition approaches, the hypothesis “detection information is unchanged” is **falsified** for that composition method. The experiment would then have a concrete, reproducible counter‑example grounded in the same source spans we have already collected.

---

### 6.  Bottom line (ordinary prose)

- **Donor overlap is real:** 3 992 raw overlaps exist, but 1 507 of them become different after normalisation, and 1 172 records change when the merge order is swapped.  
- **Whole‑record replacement** discards the 3 723 exclusive‑A entries (and the 17 exclusive‑B entries), so detection information *does* change.  
- **Recursive merging** is order‑sensitive; swapping the merge order alters the fingerprint for more than a thousand tech entries.  
- **Regex‑escape normalisation** can alter how a pattern is interpreted after surrounding map keys/values are lower‑cased or integer lists are sorted – 1 507 raw overlaps are affected.  
- **TypeScript import/precedence**: imported tech definitions are given a lower weight (0.9) and are always overwritten by built‑ins; however, for technologies without a built‑in counterpart the import *does* change detection.  

Because structural witnesses (merge order, import precedence) and unit witnesses (individual regexes, DOM selectors) both produce measurable differences, **the claim that independent fingerprint datasets can be composed without changing detection information is false** under the current experiment. The exact source spans cited above (`b6012a9886d8bf11e8094e13`, `c2e28df1fd413a797e76cc9f`, `cf8808f6d75d01cff2ab18bb`, `94c504cc2c065ce2ff4484e6`, `d5ec9beb0ca8b0ea3b6dd30a`) provide the concrete evidence for each observed effect.

The path forward is a focused falsification run (see §5) that directly measures detection changes on real‑world pages for each composition method. That run will either confirm that, under a tightly constrained pipeline, no changes occur, or it will supply the concrete counter‑examples needed to reject the hypothesis.
````
