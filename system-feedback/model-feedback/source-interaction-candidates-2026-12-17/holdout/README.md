# IF-008 follow-up — Independent holdout and citation interface

## Method and evidence

Four pinned independent public repositories (google/uuid, dustin/go-humanize, pallets/click, psf/requests), lexical 16 KiB baseline acquired by normal ases-source; exact source/cache receipts verified. Candidate [worker pin](https://github.com/rock-solid-sites/ASES/commit/af7fc199d9b2faa9bc2eadca12dc917f57755575), [external holdout run](https://github.com/rock-solid-sites/ASES/actions/runs/50029349951), [frozen protocol](protocol.json), [predeclared targets and substring checks](targets.json), [deterministic results](deterministic-results.json). Four baseline runs 50029002260, 50029011708, 50029020787, 50029029962. Artifact digest sha256:746ba1231c57fa24d343ba23f232a21bb414e54e42e4332acaef15b6cd454375. Questions pinned before acquisitions; exact literal checks frozen before adaptive projection but after baseline path/span inspection. Two absent literal probes (math.Log and with ctx) excluded as oracle misses, not counted against any variant. Checks are source substrings, not semantic entailment or independent factual answer grading. Full source stayed external, no target execution or local indexing.

## Deterministic outcome

| Case | Complete intersecting declarations | Required declarations completed | Literal checks base→adaptive | Bytes base→adaptive |
| --- | ---: | ---: | ---: | ---: |
| UUID | 11→21 | 2/2 | 4/7→7/7 | 12966→16269 |
| Go Humanize | 5→15 | 1/2 | 2/5→3/5 | 13517→16127 |
| Click | 13→33 | 0/2 | 1/4→1/4 | 14633→16334 |
| Requests | 4→9 | 0/1 | 2/7→2/7 | 14611→16328 |

45 additional complete declarations; no original spans removed; only three of seven predeclared target definitions completed. All seven targeted expansion deltas from existing verified EvidenceSession succeeded independently against baseline, including 122-line resolve_redirects. Python overload selection distinguished concrete Context.invoke from overload declarations for the experiment, using exact AST-derived ranges; installed generic symbol selector does not automatically resolve overloaded symbols. Targeted deltas have separate 8 KiB allowance beyond the initial 16 KiB; not equal total context. These are precomputed verified expansion results, served by the harness without a new external acquisition. Adaptive completion prefers cheap intersections and can favor irrelevant definitions. The holdout argues against default promotion solely on completeness counts.

## Model outcome

Two free model families on UUID and Requests only; independent prompts baseline/adaptive/targeted with compact per-span reference IDs, plus quote-copy comparison on the exact same adaptive UUID evidence. Targeted variant offered an optional tool to read admitted precomputed deltas. No external source acquisition from inference, no paid fallback. Post-hoc explicit target prefetch control supplies the Requests delta directly, labeled separately. All raw final model responses preserved in [Solar](solar-mini.md) and [Beam](beam.md). Exact citation validation binds ID to actual delivered span and checks subrange <=40 lines; quote mode additionally checks exact text. This is a strict source-supported check, not semantic verification. A malformed answer or provider failure is unscored. The displayed actual token totals include all reported rounds for each cell.

| Model | Case | Variant | Result | Valid / invalid citations | Exact cited checks | Tokens | Retrievals |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| beam | requests | adaptive | completed | 9/0 | 2/7 | 8073 | 0 |
| beam | requests | base | completed | 8/0 | 2/7 | 12462 | 0 |
| beam | requests | prefetched | completed | 9/0 | 2/7 | 11069 | 1 |
| beam | requests | targeted-resume | provider_error | — | unscored | 0 | 0 |
| beam | requests | targeted | provider_error | — | unscored | 4769 | 1 |
| beam | uuid | adaptive | completed | 8/0 | 7/7 | 11596 | 0 |
| beam | uuid | base | completed | 5/0 | 4/7 | 10183 | 0 |
| beam | uuid | quote | completed | 2/5 | 5/7 | 22363 | 0 |
| beam | uuid | targeted | completed | 8/0 | 7/7 | 18533 | 2 |
| solar-mini | requests | adaptive | completed | 10/0 | 2/7 | 6276 | 0 |
| solar-mini | requests | base | completed | 9/0 | 2/7 | 5453 | 0 |
| solar-mini | requests | prefetched | completed | 33/2 | 2/7 | 8319 | 1 |
| solar-mini | requests | targeted | completed | 9/1 | 2/7 | 5739 | 0 |
| solar-mini | uuid | adaptive | completed | 1/3 | 0/7 | 7630 | 0 |
| solar-mini | uuid | base | completed | 3/3 | 0/7 | 6313 | 0 |
| solar-mini | uuid | quote | invalid_answer_schema | — | unscored | 10196 | 0 |
| solar-mini | uuid | targeted | completed | 5/1 | 4/7 | 6412 | 0 |

Beam used both UUID target expansions and recovered 7/7 cited checks, same as adaptive and above compact baseline 4/7; targeted used 18,533 tokens versus adaptive 11,596. Solar declined expansion in both cases, despite explicitly identifying gaps in Requests. Beam retrieved Requests handler but final inference was rejected HTTP429; reconstructed visible transcript recovery HTTP400 because provider required opaque prior assistant continuation state not recorded by the harness. No tool retrieval repeated; no successful recovery claimed. Provider continuity requirements need to be retained in the authorized operation adapter; visible transcript reconstruction is not a general resume mechanism. The post-hoc prefetch control gave both models the full missing handler; their answers substantively described additional behavior (history, method rebuild, body/header purge, cookie/auth rebuild), but cited only 2/7 frozen checks correctly, same as baseline. Beam omitted new-span citations; Solar had out-of-range/wrong references. Treat this as a separation between evidence availability, use, and citation attribution, not proof that prefetch failed to improve all aspects of answer quality.

Compact references vs quote copying, same adaptive UUID evidence: Beam 8 valid/0 invalid, 7/7 with compact vs 2 valid/5 invalid, 5/7 quote; 11,596 vs 22,363 tokens. Solar compact schema parsed (1 valid/3 invalid, 0/7, 7,630 tokens); quote malformed JSON (10,196 tokens), unscored. Solar's long citation ranges violated 40-line cap even though answer incorporated relevant facts. Compact references promising, not a semantic correctness guarantee. Candidate next interface: stable handle-scoped span IDs and optional exact subrange, no model quote reproduction; resolve/verifiy references deterministically, cite exact path/range in external answer, allow whole short span reference and explicit repair for invalid IDs/ranges. Test attribution with multiple or gapped spans, coverage versus entailment. Do not change existing raw packet formats or silently mark an unsupported claim verified.

## Disposition

- Retain compact baseline and explicit bounded expansion. Do not promote preservation-first adaptive to default: it adds unrelated evidence for Click/Requests and increases context. Optional future targeted adaptive prioritization must be measured against declared source needs and expansion.
- Deployed optional contiguous view on existing public expansion handles; delta default. Reconstruct from verified state.json, not full source, no additional worker dispatch, original receipt/budget preserved. Tests: live exact Go range, same handle, default raw delta unchanged, negative controls missing/malformed state and cap.
- Advance compact citation reference as Console operation contract candidate with deterministic validation and explicit correction, not a completed production citation system.
- Console/Resource Solver next: explicit distinction evidence missing versus retrieval not called versus attempted/retrieved versus answer validated; bounded declared-target prefetch or actionable expansion continuation where appropriate, not mandatory automatic broad retrieval. Preserve operation and provider attempt identity, typed result, exact transcript/opaque continuation fields in private authorized scope before sending next inference; do not attempt to reconstruct absent provider state or redispatch an ambiguous effect. Use existing adapters/Observer/Solver rather than new service. No private conversation data in this experiment, no new scheduler, no new authorization or default projection change.

Private raw evidence and view recovery: vps-bootstrap commit 37795530550741cca727941de3c5fb5f6c12ce5f. All trials terminal, including failed response and failed continuation. 
