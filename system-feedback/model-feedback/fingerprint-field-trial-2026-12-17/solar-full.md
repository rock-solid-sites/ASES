# upstage/solar-mini-4-5-free / full

Original visible model answer, not an accepted finding. See synthesis and exact tool receipts.

````text
# Can independent fingerprint datasets be composed without changing detection information?

Short answer: only under a deliberately defined equivalence relation. The actual experiment shows that the four issues you named are not interchangeable “prettiness” concerns. Whole-record replacement, recursive merging, list-order normalization, case folding and TypeScript precedence each change what the combined data represents, and the experiment found order-dependent counts. The evidence supports unit-level structural claims and a synthetic case-insensitive-regex witness; it does not establish full detector equivalence.

## 1. What the completed experiment actually says

The verified experiment is run `50063972843` (pin `8a15803af6d23004d250818b30ce649bfc794818`). Its manifest covers exactly four public files across three repositories:

| Repository / revision | Path | Blob / SHA-256 |
|---|---|---|
| `projectdiscovery/wappalyzergo` @ `305f999a80e22863971870b7a56ac479651715c6` | `cmd/update-fingerprints/main.go` | `c0edb267ad2da02fdbf78a50de5167f383c9f4f2` / `157dc934407f654a790ffea0c4b21ed34086b8bfcbf86ed7d68a90e5a566d8bc` |
| `jakubkoje/wappalyzerpy` @ `130567cdf369087c6bd75a641795341f37eb678e` | `src/wappalyzer_pure/sync_data.py` | `e30da294ae5c0ae34cdb743e740289d53c0b72bd` / `4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d` |
| `Houseofmvps/opentechalyzer` @ `a3d30e479c91c06732ef88867d69b7feef8f3f35` | `src/fingerprints/external.ts` | `7bd49c87e8da09e7a7125f10a626fca91aaa3048` / `27bbf566c28d75cd4adb4d12e5b2d021fbfa82c828a2d3172730ba60e67b1817` |
| `Houseofmvps/opentechalyzer` @ same revision | `src/fingerprints/index.ts` | `3b4368acc698415b795ec157501cc37438ab99e0` / `71cd05f9e8d5ed51b7543d4984b150f2b5ae91daf706dfb9874a9f6cf78ceda8` |

Each listed file is exactly the file whose SHA-256 appears in the collected spans, so the source spans and the experiment manifest are consistent at the identity level. Both donor shards contain 27 shards: `enthec/webappanalyzer` and `HTTPArchive/wappalyzer`.

The donor inventory is the key numerical result:

- Raw donor records: A = 7,715, B = 4,009.
- Exact duplicate names in each donor: 0.
- Raw overlap: **3,992**.
- A-exclusive: **3,723**.
- B-exclusive: **17**.
- Of the 3,992 raw-name overlaps, **3,311 have different contents**.
- After normalization, both-normalized overlap remains **3,992**; normalized overlaps that differ are **1,507**.
- Recursive merge order difference: **1,172**; after list order is ignored, **1,123** remain different.

These are not merely counts of “same names”. They show a substantial identity/content ambiguity: 3,311 raw overlaps disagree, and even after normalization 1,507 normalized overlaps still disagree. Normalization therefore reduces disagreement (3,311 → 1,507) but does not make the datasets coincide. The 1,172 → 1,123 drop likewise shows that list order accounts for only part of the merge-order sensitivity; 49 differences survive list-order canonicalization.

The Go side shows that its fingerprint collection uses a per-key assignment merge: `fingerprints.Apps[k] = v` in `gatherFingerprintsFromURL`. That is whole-record replacement keyed by application name, not a recursive merge of subobjects. The Python experiment reports separate A_then_B and B_then_A results: A_then_B yields header `x-mode = ^a$`, while B_then_A yields `x-mode = ^b$`; `html` order flips from `["^alpha$","^beta$"]` to `["^beta$","^alpha$"]`, while the description follows the winner (A versus B). Thus the “merge order” is behaviorally observable in this trial.

The TypeScript experiment shows a separate, independent source of precedence: `getFingerprints` fills a map with external fingerprints first and then built-ins last, keyed by lowercased name. Therefore a built-in named `Fixture` overrides the imported external `Fixture` even though `external.ts` assigns the external record a weight of `0.9`. The converted external `Fixture` has header `x-mode = ^alpha$`, `scriptSrc = ["body-marker","url-marker"]`, `dom = ["div.notice"]`, and `implies = ["Other"]`; the casefold override is `{name:"Fixture", headers:{built:"yes"}}`. So lowering the case-folded key does not remove precedence; it changes which record collides, and the built-in still wins. The converted record is a transformed representation, not a byte-identical copy of the source record.

The experiment’s own limit string is important: “Exact native composition/normalization units and synthetic case-insensitive regex witness; no full detector accuracy, no real website scan; TypeScript index dependencies controlled.” So the trial is not a claim that the composed fingerprint library is equivalent to either native detector, nor that it generalizes to real websites.

## 2. Whole-record replacement versus recursive merging

The Go code is a concrete counterexample to “merge” meaning recursive. It decodes each fetched fingerprint set and copies values into the destination map by key:

`fingerprints.Apps[k] = v` (`main.go`, lines 129–186).

If the destination and source share a key such as `alpha`, the entire source record replaces the destination record; nested fields do not merge. That is the right semantics only if a fingerprint record is an atomic identity with no internal conflicts. For fingerprint data, that assumption is usually false: `headers`, `html`, `js`, `cookies`, etc. are separate detection channels, and two independent datasets may legitimately agree on a name while differing on one header or one HTML pattern. Whole-record replacement can therefore silently discard useful evidence and, more importantly, make the result depend on which dataset was fetched last.

The Python `_merge_normalized_value` is explicitly recursive for mappings: it unions keys sorted by `str.casefold`, and for each key recursively merges values. For lists it concatenates and deduplicates using a JSON serialization marker. For scalars it treats `None`, `""`, `[]` and `{}` as empty and returns the other side; otherwise it returns `primary`. That function is not a general-purpose “structure-preserving” merge: its scalar rule is primary-wins except for empty values. Consequently, recursive merging can resolve mapping conflicts but still impose a priority on scalar fields, and list merging changes list cardinality/order even after deduplication.

The experiment’s order differences are exactly the kind of consequence this produces. With A_then_B, scalar `x-mode` is A and `description` is A; with B_then_A, both are B. The list `html` preserves order rather than becoming a set, so list order itself changes the emitted array. After list-order normalization, 1,123 order-dependent differences remain, so the remaining sensitivity is not just array ordering.

A structural/unit witness therefore is: for a mapping key with differing scalar values, recursive merge is order-sensitive unless an explicit precedence rule says which side wins. Whole-record replacement is order-sensitive at the record level but does not inspect internal fields. These are different units of decision. A library that documents “we merge recursively” has not thereby defined scalar precedence, and a library that documents “last record wins” has not thereby preserved any sub-record information.

There is also a subtle point about the Python normalization evidence. `_normalize_fingerprint` is not shown to call `_merge_normalized_value`; the contiguous span covers the normalizer helpers from line 648 onward, while the merge function is at 563–597. The experiment’s `extracted_functions` list includes `_merge_normalized_value` at 563–597 and `_normalize_fingerprint` at 648–715, so the extractor sees both. But the displayed normalizer snippet shows field-by-field normalization and does not display a call to the merge helper. One should not infer from the excerpt that the merge helper is the normalizer’s implementation; the experiment reports extracted function ranges, and the source excerpt is only a contiguous window. That is a limit on source-level interpretation, not a contradiction in the reported results.

## 3. Normalization of regex escapes

The Python normalizer is highly structural: it normalizes `cats` to integer lists, `css`/`html`/`scripts`/`scriptSrc` to sorted string lists (with lowercasing where requested), `cookies`/`headers` to lowercase-keyed and lowercase-valued string maps, `js` to a string map without lowercasing keys or values, `meta` through a separate helper, and scalar fields `description`, `website`, `cpe`, and `icon` as text. It does not, in the shown span, perform regex escaping/unescaping or change regex semantics. The function names and the experiment’s phrase “normalization” do not prove that regex patterns are canonicalized; the shown code is about collection shape, key case, value case, list sorting, and scalar coercion. The `js` map is deliberately not lowercased, which shows normalization is field-specific, not a global string transformation.

That distinction matters for “without changing detection information.” A regex is not just a string; `\d`, `\D`, escaped semicolons, anchors and backreferences can encode detection behavior. If one pipeline unescapes `\;` to `;` and another leaves `\;`, the same textual pattern may mean different things in the consuming engine or may fail to parse. The Go `convertPattern` comment says Wappalyzer appends metadata with a backslash-semicolon, and it splits on `\\;`. The TypeScript code also splits on the escaped semicolon before extracting `version` and `confidence` tags. If normalization changes the escape representation but the regex compiler interprets it differently, the split itself can be wrong or the effective pattern can change. The experiment does not report a regex-escape normalization result for either language; its regex object is a small synthetic witness (`after` = `^\d+$`, `before` = `^\D+$`, and boolean probes for `ABC`/`123` around those patterns), not a corpus of escaped patterns. The source excerpt of the Go normalizer stops mid-function at line 186, so it does not show any later regex-escape logic; absence in this span is not proof that the full file lacks it.

A useful structural/unit witness is therefore a pair of records where the only difference is an escaped versus unescaped separator or escape in a regex, and where the consumer’s parser treats them differently. The experiment does not supply that pair. What it does supply is a warning: normalization that is safe for data values (`cookies`, `headers`, list order) is not automatically safe for patterns. A normalizer that lowercases regex source can change case-sensitive matching; a normalizer that unescapes can change token boundaries; a normalizer that sorts alternatives can change capture semantics only if the engine uses ordering, but more importantly it changes the represented pattern text. The experiment’s limits exclude full detector accuracy, so these remain design/verification concerns rather than measured failures.

## 4. TypeScript import and precedence

The TypeScript index is explicit about precedence: external records are loaded first and inserted into `merged` under `fp.name.toLowerCase()`; then `BUILTIN_FINGERPRINTS` are inserted last, also keyed by lowercased name. Because `Map.set` overwrites, the built-in wins on collision. The comment says built-ins are applied last “so a curated definition always wins over an imported one.” This is a deliberate policy, not an accidental import-order effect.

The external converter independently assigns `weight: 0.9` to imported definitions and comments that they are “broader and less curated than the built-ins, and a wrong confident answer is worse than a hedged one.” That weight is a per-record metadata choice; it does not override the map insertion order in `index.ts`. In the synthetic `Fixture` case, the converted external record has `headers.x-mode = ^alpha$`, while the built-in override has `headers.built = yes`. The reported result is `casefold_builtin_override: [{name:"Fixture", headers:{built:"yes"}}]`, so the built-in replaced the external record at the lowercased name `fixture`. Thus case folding does not create a merge; it can make two different original names collide and then let built-in precedence discard one of them.

There is also a transformation loss in `convertPattern`: it splits on the metadata separator, converts `\1` version references to `$1`, and maps confidence from 0–100 into a clamped 0.05–0.99 range. It takes only the first element when a field is an array (`convertPatternRecord` uses `raw[0]`), and it discards relationship confidence tags via `strip` for `implies`, `requires`, and `excludes`. These are representation conversions, not neutral copies. A dataset exported from Wappalyzer and a dataset exported in the TypeScript `Pattern` shape are therefore not interchangeable at the record level even before merging. The experiment’s converted `Fixture` shows the result of that conversion: `scriptSrc` contains two separate patterns, `dom` is a list, and `implies` is `["Other"]`; those are post-conversion values, not necessarily the original Wappalyzer JSON.

The key distinction is between “same name after case folding” and “same detection information.” Case folding is an identity choice. If names are intended to be case-sensitive identifiers, folding changes the namespace and can merge distinct technologies. If names are intended to be case-insensitive, folding is appropriate but must be accompanied by a defined conflict policy. The TypeScript code chooses last-write-wins with built-ins last. That is a valid policy, but it is not “no change”: it changes which record is present and drops the losing record’s fields. The experiment’s `casefold_builtin_override` is exactly a structural witness of that drop, not a demonstration of equivalence.

## 5. What is verified versus what is not

Verified by the retained handles and citation resolution:

- The Go span `b6012a9886d8bf11e8094e13`, lines 129–186 of `cmd/update-fingerprints/main.go` at the manifest revision, is valid and shows the per-key replacement loop.
- The Python span `c2e28df1fd413a797e76cc9f`, lines 563–597 of `src/wappalyzer_pure/sync_data.py`, is valid and shows recursive mapping merge plus list concatenation/deduplication and empty-scalar priority.
- The Python span `cf8808f6d75d01cff2ab18bb`, lines 648–767 of the same file, is valid and shows field-specific normalization, including sorted lists, lowercase maps for cookies/headers, non-lowercased `js`, and scalar text handling.
- The TypeScript span `94c504cc2c065ce2ff4484e6`, lines 132–248 of `src/fingerprints/external.ts`, is valid and shows pattern conversion, metadata splitting, confidence clamping, first-element-only record conversion, and `weight: 0.9`.
- The TypeScript span `d5ec9beb0ca8b0ea3b6dd30a`, lines 61–77 of `src/fingerprints/index.ts`, is valid and shows external-first, builtin-last map insertion with lowercased keys.
- The experiment manifest’s four file identities and two 27-shard donor inventories are consistent with the collected spans’ hashes and paths.

The citation batch initially treated `d5ec9beb0ca8b0ea3b6dd30a` as belonging to the `external.ts` evidence; it was invalid there (“unknown reference for evidence/view”). Resolving it against its own `index.ts` handle succeeded. That is a citation-placement correction, not a source-content change. All five substantive spans are individually valid; the batch’s overall `all_valid: false` is due to the misplaced ref, and the correct placement is confirmed.

Not established:

- Full detector equivalence between a composed dataset and either native detector.
- Equivalence on real websites or production traffic; the experiment explicitly excludes real scans and accuracy claims.
- That regex-escape normalization is semantically safe in general. No such result was measured; the regex object is a synthetic witness.
- That list-order canonicalization removes all merge-order effects. 1,123 differences remain after list order is ignored.
- That case-insensitive name folding preserves identity. The TypeScript test shows a built-in override after folding, which is a precedence/collision result, not evidence that folding is semantically correct for every naming scheme.
- That the displayed Python normalizer calls the displayed merge helper. The excerpts are contiguous source windows, and the extractor’s function ranges do not by themselves prove call edges.
- That the Go file’s later lines contain no regex logic; the collected span ends at 186 and the manifest file is 334 lines total, so later code remains unknown.

## 6. Limits and the next falsifying experiment

The central limitation is unit mismatch. “Detection information” is not a single scalar. It includes record identity, field presence, field values, pattern syntax, list/order semantics, confidence, weight, relationship fields, and precedence. A composition can preserve one unit and change another. The experiment’s own limit string says it uses exact native composition/normalization units and a synthetic case-insensitive regex witness, so it can support statements about those units but not about detector behavior as a whole.

A concrete falsifying experiment would need to predefine equivalence at the level of a detector’s observable output, not merely at the level of fingerprint records. For example:

1. Build a fixed corpus of synthetic web responses containing controlled headers, HTML, cookies, JavaScript markers, and URL patterns, including cases where two donors share a name but differ in exactly one field, and where one name differs only by case.
2. Run the native A detector, native B detector, and the proposed composition on each response, with a fixed request order and a fixed rule for which donor wins on collision.
3. Define the prediction before running: if composition is information-preserving, its classification/evidence set should equal the union of donor evidence with a documented precedence, and should not lose a detector that would fire on a response where only the losing donor’s field matches.
4. Include a negative case where whole-record replacement discards the only matching header from the losing donor, and a positive case where recursive merging preserves it. If the composed result differs from the documented union/precedence prediction, the “no change” claim is falsified.
5. Separately test regex escapes: feed the same logical pattern in escaped and unescaped forms through the actual consumer, and test a pattern where an escaped semicolon is part of the regex versus a metadata separator. If the parser or match outcome differs, escape normalization is not semantically neutral.
6. Test TypeScript precedence by making the external and built-in records differ in a field that affects detection, and by using a case-variant name that should or should not collide according to the intended namespace. The falsifier is any result where the chosen precedence changes detection in a way not accounted for by the documented policy.

The next experiment should also report the full manifest and source-span hashes, not just aggregate counts. The current counts are useful, but the 1,507 normalized-overlap differences and 1,123 post-list-order merge differences are the quantities that make “compose without changing detection information” a claim requiring a defined conflict policy. Without that policy, the honest conclusion is: the datasets can be combined as data, but the combination will change representation and, under the observed order-sensitive cases, can change which fingerprint fields are present. Whether that changes detection depends on the detector and on an explicitly defined equivalence; the completed experiment does not prove it, and its synthetic limits mean it cannot be used to assert full equivalence.
````
