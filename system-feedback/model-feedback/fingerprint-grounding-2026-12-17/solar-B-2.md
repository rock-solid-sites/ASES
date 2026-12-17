# upstage/solar-mini-4-5-free / B / repetition 2

Original visible answer, not an accepted scientific synthesis. Audit in adjudication.json.

````text
I read all four evidence sources and the counterexample witnesses. Here is the assessment.

## 1. FP-COMP-03B donor-derived results (run 50075567450, verified artifact)

- **Shared names:** 3,992 (names present in both donor inventories). **Eligible names:** 30, split as 0 conflicting (same-key conflicts) and 30 disjoint. **Selected names:** 6 — 1C-Bitrix, CentOS, DNN, Darwin, Fastly, HTTP/2. **Observations:** 30 pair-specific comparisons per engine and per comparator; **datasets** = 30 configurations, not extra observations.
- **Comparison counts (unequal presence outcomes, not test counts):** go AB 0, go BA 0, go union 0; python AB 0, python BA 0, python union 0. Zero means all 30 tested comparisons matched, not that no positive outputs exist.
- **Independent baseline:** both engines show 12/12 positive matches and 0/24 negative matches — i.e. the independent donors detect on their own positive inputs and are silent on absent/negative inputs. This is what makes the zero mismatch count informative: the comparison was run where the reference is nonempty.
- **Meaning:** the composed (recursive-merge) presence output agreed with the reference (union of the two independent donor outputs) for every tested disjoint pair, in both merge orders, in both engines. **Independent positives/negatives:** 12 and 24 trials per engine. Note the zero eligible conflict stratum means the selection rule admitted no conflicting-key pairs; that is a selection outcome, not evidence that no conflicts exist or that all compositions are equivalent. This is projected header-rule behavior on synthetic observations, not full donor records, live sites, confidence or relationship equivalence.

## 2. FP-COMP-02 native control (run 50071494158, verified artifact)

180 observations per engine per comparator. Counts, Go and Python identical:

- compatible union presence mismatch: 0
- scalar AB presence mismatch: 36
- scalar BA presence mismatch: 36
- version union presence mismatch: 0
- version union raw outputs: 30

Denominators: 180 observations per engine/comparator. The 36 scalar mismatches are presence mismatches only; the raw-output counter (30) is separate and not ground truth — presence can agree while the full emitted name/version set differs, and no installed-version ground truth is measured. Both `scalar` and `version` are listed positive cases.

## 3. Exact witnesses

**Scalar** (observation IDs 8 and 4, identical in both engines; AB = merge order A then B, BA = reverse):

- AB: A = ∅, B = ["Fixture"], actual composed = ∅. Union reference = {"Fixture"}. So the composed output **lost** B's detection.
- BA: A = ["Fixture"], B = ∅, actual = ∅. Union reference = {"Fixture"}. So the composed output **lost** A's detection.

These are independent donor outputs (A and B within the same engine) versus the composed output; the divergence is in the composition, in both argument orders, in both engines. In each case the independent donors are nonempty and the merge drops the content — a genuine positive discrepancy, not a presence-vs-absence artifact of the reference.

**Version** (observation ID 62, identical in both engines): A = ["Fixture:1.2"], B = ["Fixture:2.3"], actual = ["Fixture:1.2"]. Union reference = both versions. The composition retained the older label and dropped 2.3. These labels are competing emitted evidence, not a correctness ranking — I make no claim about which version is right.

## 4. Pinned merge policy and citation/provenance

- Collected span `_merge_normalized_value`, lines 563–597 (26 added lines) of `src/wappalyzer_pure/sync_data.py` at revision `130567cdf369087c6bd75a641795341f37eb678e`, blob `e30da294ae5c0ae34cdb743e740289d53c0b72bd`, file sha256 `4442c6489ec589efb85345e888d24e2d3a141d2ab382997c4896d565a9a8be5d`. Verified true, status "expanded", partial repository coverage.
- **Policy as delivered:** mappings merge recursively with keys sorted by `str.casefold`, where a null on one side lets the other through; lists merge by concatenation with duplicates removed (dedup key = `json.dumps(item, sort_keys=True)`); otherwise a falsy primary (`None`, `""`, `[]`, `{}`) yields secondary, else primary. This is a first-non-null / primary-wins policy with list dedup, not a symmetric union — consistent with the AB/BA asymmetry and the dropped side seen in the witnesses.
- Citation: ref `c2e28df1fd413a797e76cc9f`, range 563–597, resolved with `all_valid: true`; the tool explicitly states **claim entailment was not assessed**. Also, this is a derived span-reference annotation of verified state (state sha256 `986864cc…`, delta sha256 `28fbdd7a…`), with 9 lines already delivered; it is not the original delta artifact, and unread source remains unknown.
- Provenance: run 02 (FP-COMP-02) pin `a7f4e369b4576fc44455c2706d907dba47af5842`, artifact sha256 `017d3e80…`, manifest `7d84352a…`, protocol `46495377…`, 32 manifest entries, **0 donor shards**. Run 03 (FP-COMP-03B) pin `838f846c2e4627212038ca15865b96986a603ce6`, artifact sha256 `8ff92016…`, manifest `981fa7e6…`, protocol `8fdafc4c…`, 86 manifest entries, **54 donor shards**. Both name the same merge source file, revision and sha256. Scope: retained artifact and source identity, not upstream re-acquisition.

## 5. Strongest justified conclusion and limits

**Verified:** In FP-COMP-02's native control, the recursive merge is presence-faithful for compatible unions (0/180) and versions (0/180), but fails scalar presence asymmetrically in both directions and in both engines: the composed output can drop a nonempty independent donor result (observations 4 and 8), and for versions it can drop the higher label (observation 62). In FP-COMP-03B, on the 30 disjoint selected pairs, the composition matched the union reference exactly, with an independent baseline of 12/12 positives and 0/24 negatives per engine.

**Interpretation:** The strongest justified statement is narrow — the tested composed merge preserved detector information for the disjoint subset that FP-COMP-03B admitted, while the FP-COMP-02 control demonstrates the same merge implementation is not information-preserving in general for scalar and version evidence. The two results are not contradictory: one is a filtered disjoint-only selection (0 conflicts), the other is a fixture-level control exposing drop-out in the scalar/version paths. Fingerprint composition therefore appears to preserve detector information only where the evidence is disjoint and the relevant fields are union-compatible; scalar and version composition can lose information and are the exposed risk.

**Unknowns and limits:** 3,992 shared names reduce to 30 eligible and 6 tested, so the generalization is to a small, filtered, synthetic subset; the empty conflict stratum cannot speak to conflicts. No browser, live-site, full-donor-dataset, confidence/relationship equivalence, TypeScript-detector, or installed-version ground truth was measured. The version witness shows a label drop without establishing which label is correct. Provenance confirms retained receipts and source bytes at a pin, not a fresh upstream fetch; the citation validates the span location, not any claim's entailment; and the merge source is only partially covered (863-line file, 35 lines read here). No new experiment was dispatched and no real-site claim is made.
````
