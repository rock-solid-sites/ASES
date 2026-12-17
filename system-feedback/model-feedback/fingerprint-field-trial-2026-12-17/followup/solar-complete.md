# upstage/solar-mini-4-5-free / complete — follow-up

Original visible response, not accepted findings. Terminal status completed; see synthesis for independent audit.

````text
All five citations validate. Here is the report.

## Short answer

The experiment (run 50063972843, FP-COMP-01, verified artifact) does **not** show that independent fingerprint datasets can be composed without changing detection information. The most defensible statement is narrower: composition can be made *ordering-stable and loss-free at the normalization/merge layer* (with the right choice of merge and with regex-escape/import precedence handled explicitly), but the measured facts show that the datasets overlap far more than they differ, that order-dependent merge effects are substantial, and that no structural witness establishes full detector equivalence.

The verified artifact is real: receipt pin `8a15803af6d23004d250818b30ce649bfc794818`, artifact 17121422174, digest `sha256:d18545c17be3b970851cbec7a127d9f9db748c5eba6b2d71bfa474d86aa2d1e6`, report SHA `4b171eb777004aa921f3cf71498f1b955c6341e2fba46dd6deef2bcce786734e`, manifest SHA `5d503b37d2cce9f89ddf8ec4c444c2a371054df336d64089861a09b6bf13dcd6`, protocol SHA `f54683e508b33e0498a3c92ae10b7b78d65c7711f1d99c3e76c411a0c42cc1bd`.

## What the manifest verifies

`inspect_manifest` returns four files, all with blob identities, sha256, byte counts, and revision pinning, across two shards (27 and 27):

- `projectdiscovery/wappalyzergo` @ `305f999a80e22863971870b7a56ac479651715c6`, `cmd/update-fingerprints/main.go`, blob `c0edb267ad2da02fdbf78a50de5167f383c9f4f2`, sha256 `157dc934…d68a90e5a566d8bc`, 10201 bytes.
- `jakubkoje/wappalyzerpy` @ `130567cdf369087c6bd75a641795341f37eb678e`, `src/wappalyzer_pure/sync_data.py`, blob `e30da294ae5c0ae34cdb743e740289d53c0b72bd`, sha256 `4442c648…a8be5d`, 30170 bytes.
- `Houseofmvps/opentechalyzer` @ `a3d30e479c91c06732ef88867d69b7feef8f3f35`, `src/fingerprints/external.ts`, blob `7bd49c87e8da09e7a7125f10a626fca91aaa3048`, sha256 `27bbf566…817`, 11692 bytes.
- Same repo revision, `src/fingerprints/index.ts`, blob `3b4368acc698415b795ec157501cc37438ab99e0`, sha256 `71cd05f9…706dfb9874a9f6cf78ceda8`, 2907 bytes.

Shard coverage is symmetric at 27 records per source (`enthec/webappanalyzer`, `HTTPArchive/wappalyzer`), matching the inventory's 7715 and 4009 total records per donor. Note the manifest is a source blob manifest, not a runtime evidence manifest: it pins the code that implements the operations, not the measured outputs.

## The real donor overlap and order-dependent counts

This is the central empirical result, and it is counterintuitive:

- `raw_overlap` = **3992**; `exclusive_A` = **3723**; `exclusive_B` = **17**.
- `raw_overlap_different` = **3311**.
- `both_normalized_overlap` = **3992** (normalization collapses the overlap set to itself, no growth or shrinkage of the shared universe).
- `normalized_overlap_different` = **1507** — i.e. of the 3992 shared names, 1507 differ in at least one field once normalized.
- `recursive_merge_order_different` = **1172** — i.e. a recursive merge of the same pair yields a different result under swap in 1172 cases.
- `differences_after_list_order_ignored` = **1123** — collapsing list-order noise alone leaves 1123 residual differences, so most of the order sensitivity is *not* list order.

Interpretation: the donor overlap is genuinely large in count (3992 names shared) but almost entirely *substantively different* (3311 raw differences; 1507 normalized). Composition is not a minor tweak — it is a disagreement-resolving operation on the majority of shared records. And because normalization is stated to be applied before merge (`both_normalized_overlap` still 3992), normalization is not the source of the divergence; the merge itself is.

One honest caveat: the inventory does not report the fraction of records affected by *field-level* vs *name-level* disagreement, nor the direction of disagreement (which record is correct). So "different" is not "wrong", and the experiment does not adjudicate which side wins. The limits string says exactly this: no full detector accuracy, no real website scan.

## Whole-record replacement

The Go path shows a concrete replacement semantics, not a merge: in `gatherFingerprintsFromURL`, the decoded `fingerprintsOld.Apps` is copied into `fingerprints.Apps` key-by-key with `fingerprints.Apps[k] = v`. That is **whole-record replacement keyed by app name**, per key. It is also non-deterministic in a specific way: iteration over `fingerprintsOld.Apps` is a Go map range, so *which* key/value pairs arrive first is unspecified, and the loop overwrites the accumulator's entries rather than deep-merging them. The visible span is `cmd/update-fingerprints/main.go:129–186`, ref `b6012a9886d8bf11e8094e13`.

Counterexample to a naive "replacement is safe" reading: replacement is safe only under a total, stable key ordering and only if the incoming record is authoritative for every field. It is not safe for accumulating fields — `html`, `headers`, `scriptSrc`, `implies`, `requires` are inherently sets/lists where the union is the natural composition. Replacing `implies` wholesale drops the incoming `requires`/`excludes` edges, changing what the detector infers. So whole-record replacement preserves *names and per-key values* but changes *relationship information*, which is exactly the class of detection information the experiment cannot see (no scan, no accuracy).

## Recursive merging

The Python merge is explicitly recursive and structural, not list-deduplicating at the top level alone. In `_merge_normalized_value` (`src/wappalyzer_pure/sync_data.py:563–597`, ref `c2e28df1fd413a797e76cc9f`):

- Mappings recurse key-wise, over `sorted(set(primary) | set(secondary), key=str.casefold)`, with None-fallback semantics: a `None` primary takes the secondary value, a `None` secondary takes the primary value, and otherwise recurses. Note the asymmetry: `None` is treated as "absent" for mappings, but a *legitimately empty* mapping value also falls through to the base cases below.
- Lists are concatenated and deduplicated by `json.dumps(item, sort_keys=True)` marker — a **structural JSON-canonical** dedup, not a semantic one. Two items equal under case-folding or under regex-equivalence but not under JSON equality will both survive. This is a real, concrete limitation of "list order ignored" ≠ "list content equivalent".
- Scalars: `if primary in (None, "", [], {}): return secondary; return primary`. This makes **primary win on any non-empty scalar**, which is an ordering-sensitive rule by construction: swapping A and B flips which scalar survives wherever both are non-empty.

That last line is the mechanism behind `recursive_merge_order_different = 1172`. And because the scalar rule is primary-wins, the merge is **not commutative** in general, only approximately so after the later list-order-insensitive comparison (`differences_after_list_order_ignored = 1123`). The residual 49-case gap (1172 − 1123) is attributable to list order, but the 1123 is genuine structural order dependence.

Also worth noting: `primary in (None, "", [], {})` is a value-based membership test on a tuple. For an unhashable or array-like primary this is only evaluated as an equality chain, and it will raise or behave unexpectedly for objects without clean `__eq__`/`__hash__` — a real edge-case risk for nested structures passed as scalars.

## Normalization of regex escapes

The TS converter `convertPattern` (`src/fingerprints/external.ts:132–248`, ref `94c504cc2c065ce2ff4484e6`) does something specific and important: it splits the Wappalyzer dialect on `\;`, takes `parts[0]` as the regex, converts `\1`-style backreferences in `version` into `$1` via `value.replace(/\(\\d\)/g, '$$$1')` — wait, precisely: the code is `value.replace(/\\(\d)/g, '$$$1')`, i.e. it replaces a backslash-digit with a dollar-sign plus that digit. It also **clamps confidence** to `[0.05, 0.99]` and discards `requires`/`excludes` metadata via the `strip` helper (splitting on `\;` and trimming).

Two concrete things follow, and they are the crux of "normalization of regex escapes":

1. **Backreference translation is lossy in a checkable way.** Wappalyzer's `\1` refers to group 1 of the *same* pattern; converting to `$1` in a different pattern dialect is only equivalent if group numbering and the surrounding groups are unchanged. `convertPattern` does not renumber groups, does not verify group count, and does not handle named groups or escaped backslashes that are *not* backreferences (e.g. a literal `\1` in a character class or an escaped backslash before a digit). So two records that are semantically identical in Wappalyzer can produce different TS `re`/version strings, and vice versa. This is a normalization step that can *create* differences, not just preserve them — the opposite of what "compose without changing detection information" requires.

2. **Confidence clamping changes semantics silently.** `Math.max(0.05, Math.min(0.99, n / 100))` means a Wappalyzer pattern with confidence outside that range is altered. Any detector behavior driven by confidence is changed by construction. The experiment's regex witness (`123_after`, `123_before`, `ABC_before`, `ABC_after`) is described in the limits as a *synthetic case-insensitive regex witness* — it tests case-insensitivity behavior of the regex engine, not confidence clamping or backreference round-tripping. So the regex evidence does **not** cover the escape-conversion risk above.

The Python side does not touch regex escapes at all: `_normalize_fingerprint` (`:648–767`, ref `cf8808f6d75d01cff2ab18bb`) lowercases keys/values for `cookies`, `headers`, `html`, `scripts`, `scriptSrc`; leaves `js` case-preserving (`lowercase_keys=False, lowercase_values=False`); and passes `re`-like strings through unchanged. There is no escape normalization, no backreference conversion, no confidence clamping in Python. **Asymmetry is the finding**: the two languages normalize different aspects (Python: case + sort + type coercion; TS: dialect translation + confidence clamp + metadata strip), so "the same" fingerprint record can be normalized differently depending on which pipeline consumes it. Any cross-language composition therefore changes detection information even when the merge is order-stable.

## TypeScript import/precedence

`src/fingerprints/index.ts:61–77` (ref `d5ec9beb0ca8b0ea3b6dd30a`) shows the precedence explicitly: external fingerprints are loaded first and inserted into `merged` keyed by `fp.name.toLowerCase()`, then built-ins are inserted **last** over the same lowercased keys, so "a curated definition always wins over an imported one" (the source's own comment). The cache returns early if `options.external !== false` and a cache exists.

This is a real precedence rule, and it has three consequences that matter for the question:

- **Case-folded key collision is the merge key, not the record identity.** External and built-in are joined on `name.toLowerCase()`. Two records differing only in case collapse to one, and the built-in wins. That is a *deliberate* information loss (the external record is discarded), and it is invisible to any comparison that treats records as name-keyed without folding.
- **The merge order is load-bearing and hard-coded** (external first, built-ins last). It is not configurable through the public options object beyond `external`. Swapping import order would flip precedence for every colliding name. This is the TypeScript analogue of the Python scalar primary-wins rule: precedence is a property of the composition order, not of the data.
- **`index_function_lines: [61, 77]`** in the experiment output matches this span exactly, confirming the measured unit is the whole composed getter, not a per-fingerprint function. That is why the experiment can claim precedence behavior but cannot claim per-record equivalence.

## Structural/unit witnesses vs full detector equivalence

Distinguish sharply:

- **Structural/unit witnesses** (what the experiment actually has): the manifest pins file hashes and revisions; the spans pin exact line ranges for the merge function (`:563–597`), the normalizer (`:648–767`), the TS converter (`:132–248`), and the TS precedence getter (`:61–77`); the inventory gives record counts, overlap counts, and order-difference counts; `index_function_lines` pins which unit was measured; the Go span pins the replacement loop. These are *proofs of mechanism* and *measurements of set cardinalities*, not proofs of behavioral equivalence.
- **Full detector equivalence** would require: for a defined input distribution (real pages or a defined synthetic corpus), the composed detector and the reference detector produce the same *detection output* (set of matched technologies with confidence/priority) on every input, under a defined notion of "different" (exact match, superset, Jaccard threshold). The experiment explicitly disclaims this: "no full detector accuracy, no real website scan." No such equivalence claim is available, and none should be inferred from the counts.

A useful counterexample to over-reading the numbers: `exclusive_B = 17` is tiny, so the two datasets are *mostly* the same universe; but 1507 of the 3992 shared records differ after normalization, and 1172 merge orders differ. A small exclusive set plus large shared difference is a signature of **high-name-overlap, low-value-overlap** — which is exactly the regime where "compose without changing detection information" fails, because the shared names are where conflicts live.

## Verification status of the citations

All five handles were collected with contiguous views and validated in two citation batches (four groups, then one group):

Batch 1: Go `b6012a9886d8bf11e8094e13` @ `main.go:129–186` (file sha `157dc934…d68a90e5a566d8bc`, wappalyzergo @ `305f999a…`); Python merge `c2e28df1fd413a797e76cc9f` @ `sync_data.py:563–597` (sha `4442c648…a8be5d`, wappalyzerpy @ `130567cd…`); Python normalizer `cf8808f6d75d01cff2ab18bb` @ `sync_data.py:648–767` (same file/sha); TS converter `94c504cc2c065ce2ff4484e6` @ `external.ts:132–248` (sha `27bbf566…817`, opentechalyzer @ `a3d30e47…`). Batch 2: TS precedence `d5ec9beb0ca8b0ea3b6dd30a` @ `index.ts:61–77` (sha `71cd05f9…8ceda8`). All four and the single group report `all_valid: true`, `valid: 4`/`1`, `invalid: 0`, `unresolved: 0`, `claim_entailment: not_assessed`. So the *locations* are verified and contiguous-complete (`complete_requested_range: true`, `already_delivered_lines` noted), but the operation explicitly does **not** assess whether my prose claims are entailed — the spans are evidence of mechanism, not proof of my interpretation.

## Limits

- The inventory is aggregate: no per-record difference detail, no field-level breakdown, no direction/winner adjudication, no confidence or accuracy numbers.
- Only two donors, two shards of 27 each; no third dataset, no cross-dataset triangulation.
- The regex witness is synthetic and case-insensitive-focused; it does not test backreference round-trips, confidence clamping, or escaped literals — the very things the TS converter changes.
- The TS index dependencies are "controlled" per the limits; the precedence claim is about the shown function, not about loader resolution order in the whole build.
- The Go path is a URL-gathering/refresh routine, so its replacement semantics describe a refresh path, not necessarily the runtime composition used for detection.
- The Python `primary in (None, "", [], {})` scalar rule and the JSON-marker list dedup are structural choices with edge cases (non-string/scalar objects, semantically equal but differently-encoded list items) that the experiment does not enumerate.

## Next falsifying experiment

The clean falsifier for "independent datasets can be composed without changing detection information" is a **behavioral, not structural, test**: take the two verified donor inventories, apply the exact merge (Python recursive) and the exact precedence (TS built-in-last) to produce a composed fingerprint set, then run a **fixed corpus of web pages** — including pages exercising the three known risk points: (a) a shared app name where A and B disagree on a required header/html pattern, (b) a name differing only in case so the folded key collides, and (c) a pattern with a `\1` backreference or a confidence outside `[0.05, 0.99]`. Compare detection output between (i) the composed pipeline, (ii) A alone, and (iii) B alone, under a pre-registered equivalence predicate (exact matched-set equality, plus a separate reported Jaccard).

Prediction if the composition is information-preserving: composed output equals the superset-consistent reference on every corpus item, and the 1507/1172 differences are confined to fields never consulted by the detector. Prediction if it is not: at least one corpus item changes matched technology, priority, or confidence, and the change traces to the scalar primary-wins rule, the folded key collision, or the backreference/confidence conversion. The decisive falsifier is any single item where composed ≠ both A-alone and B-alone — that would show composition introduces information absent from both donors, which no structural witness can currently rule out. If instead composed always equals A-alone or B-alone per item, that is strong evidence that precedence, not merging, is the operative rule — and it would still not establish full detector equivalence, only precedence determinism.
````
