# Typed Haskell composition — executed qualification

Date 2026-12-09; ASES-39 / WNASES-61. Frozen plan 742e6bc (before implementation); CI source edd5541a95f38ae74098a4cd264ac6d2bc57839e. [Successful public GitHub-hosted run 48219902061](https://github.com/rock-solid-sites/ASES/actions/runs/48219902061), 03:18:43–03:19:13 UTC. GHC 9.14.1, -O2 -Wall -Werror, base only; Python 3.14.4 / SQLite 3.46.1. No VPS Haskell compilation, inference, provider access, private data or paid runner. First [run 48219768236](https://github.com/rock-solid-sites/ASES/actions/runs/48219768236) failed before behavioral tests: ambiguous Foldable/Read type in plain comparator fixture reader. Fixed with explicit String -> [Claim] annotation; retained log. Neither rule nor oracle changed. The fixture record serializer was corrected before first dispatch. No claim that compilation failure is red behavioral evidence.

## Actual results

| Interpretation/control | Original corpus |
| --- | --- |
| Existing pure Python | 780/780 |
| Existing handwritten SQL | 780/780 |
| Plain Haskell | 780/780 |
| Composed Haskell evaluation | 780/780 |
| SQL generated from typed Haskell rule list | 780/780 |
| Rejection reason sets | 780/780 |
| Independently specified dependency sets | 10/10 rules |

All original 780 labels include repeated valid bundles; not 780 distinct requirements. Generated omitted-caller and inclusive-expiry variants reproduce exactly the prior four and three wrong verdicts. Full emitted query passes. Unknown flags use explicit qualification and nullable balance uses COALESCE, not unchecked boolean coercion.

## Requirement extension

Prior domain assumed positive amounts. Expand to enforce positive amount, including zero and negative controls per each of three claim positions; exact balance and one-unit neighbors. Twelve new bundles: six invalid and six valid. Old composed evaluator and generated SQL each erroneously accepted the six newly invalid cases relative to the extended contract. Add only the following rule to the composed specification:

```haskell
extended = rules ++ [("positive_amount", lt (int 0) (field amount))]
```

No changes to Eval, SQL or Deps implementations. New evaluator, reason sets and generated SQL each match 792/792; all 11 named dependency sets match independent expectations. Existing plain comparator intentionally models original domain only; not claimed qualified against extension. The change is predetermined, not a blinded held-out change; the generic algebra already had the necessary operators. A new operation outside that algebra could require all interpreters to be extended. No comparative maintenance or performance conclusion.

## Construction vs execution

The emitted SQL files and dependency projection in evidence/ were extracted from actual successful CI output. Both generated queries replayed separately using the preexisting SQLite harness on VPS, where GHC is not installed: 780/780 and 792/792. This is concrete evidence that the expression language and execution representation can differ without a Haskell runtime or interprocess call in the query execution path. The harness uses Python only to supply fixtures and invoke SQLite. Full CI log digest and selected result JSON retained; CI link contains full run. Source field definitions associate names with projections manually; the type system alone does not prove this mapping or SQL semantic preservation. The verifier uses independently labelled bounded normalized inputs, not a proof over arbitrary claims.

The generated dependencies make potential invalidation explicit: amount affects balance and positive_amount, now affects expiry, caller affects caller qualification. This does not yet prove incremental computation or safe cache reuse. The predicate's input is a normalized symbolic bundle; real binding, bundle membership, source/schema revision, identity, snapshot/period, and authority provenance must be accounted for outside this rule-level dependency map. Never cache grant/launch authority or skip required transaction-time validation. Haskell's Integer and SQLite arithmetic are not equivalent for arbitrary unbounded values; scope stays bounded. The query groups only existing nonempty bundles; empty/duplicate/missing membership, wire schema and overflow are not qualified.

## Next construction experiment

Keep source-level composition optional and physical boundaries sparse. Reuse the existing Rust/SQLite reservation reference and corrected lifecycle. First derive actual owner/payer and per-account/project/caller/route/funding qualification from authoritative synthetic relations instead of precomputed flags; make the composed predicates and independent oracle operate on that real schema. Then test atomic multi-account transaction, replay, revalidation and disclosure/receipt scope from the already frozen crosswalk, including exact unchanged balances on rejection. Compare plain relational implementation and generated query in the same transaction, not a per-rule Haskell runtime. Subsequently evaluate incremental/reuse interpretation and actual total cost, plus a genuinely held-out change requiring no bespoke interpreter patch. Independent reviewers and full controlled production admission remain outstanding. Do not infer language preference or construct general IR/compiler. Observer unchanged.
