# Source representation console (qualified candidate)

A companion to CodeGraph repository research v2.1.0, not a replacement engine or new service. Scope: pinned public GitHub source on an admitted Linux x64 worker. Use the existing CodeGraph portable worker and approved release. The controller supplies trusted worker path/revision, graph archive path and (restore only) expected digest, and a prepared native Reach runtime for Gleam requests. The runtime setup is automated by setup-native.sh; it uses the pinned Reach/Glance and existing archived dependency lock and patch. Do not run target project builds or execute repository code.

## Invocation

```sh
python3 research/source-representation/console.py --request request.json --worker "$WORKER" --worker-revision "$WORKER_REV" --archive "$GRAPH" --out "$OUTPUT"
```

Use --digest for exact verified graph restore; never silently rebuild. For native Gleam supply --analyzer with the prepared runtime. Example request:

```json
{"repository":"jmespath/jmespath.py","revision":"2812594e69d43098ef60f81f4efc404c071b0418","intent":"call-sites","file":"jmespath/parser.py","focus":["Parser._expression"],"max_rows":60,"max_bytes":8192}
```

Intent structure accepts existing typed CodeGraph operations. Intent call-sites routes .py with exact class-method focus to CodeGraph plus bounded Python AST, .gleam under a selected root (default src) to patched native Reach plus CodeGraph coverage. Unsupported scopes fail closed; use structure for supported CodeGraph languages. Native Gleam source inventory and all tagged IR sites retained; selected file view is bounded. The validated semantic packets preserve candidate, observed and unresolved distinctions. Python AST same-class receiver is a candidate, not runtime resolution; scope is limited, no cross-module import/data/control-flow authority. Reach direct static observations are not verified compiler bindings on arbitrary source. Native/generated layers are not merged. Retained-gleam mode in represent.py uses existing exact fixture and module-scale archives. Fresh Glimpse, native LSP and generated compiler routes are not generally wired; use retained evidence or qualified separate instruments until adapters are generalized.

answer.json/answer.md are bounded projections; full/ retains underlying evidence and raw operations. receipt.json binds exact request and view/archive digests. Reproject an identical examination scope at a different row/byte budget without extractor calls:

```sh
python3 research/source-representation/reproject.py --prior "$PRIOR" --receipt-sha256 "$TRUSTED_RECEIPT_SHA" --request new-budget.json --out "$OUTPUT"
```

Keep prior evidence available; projection uses a relative reference, not a duplicate of raw results. Different source or examination scope requires extraction. No automated durable multi-provider cache broker, private/uncommitted source admission or production promotion. Existing approved archive storage route remains authoritative.

## Qualification

- 49421811142: fresh JMESPath and restore, 9/9 selected named pairs, 13 unknown sites, identical views, 20,421 bytes raw vs 11,756 JSON/5,692 Markdown; retained Gleam oracle 8/8, two native-only pairs, 31 agreeing fixture bindings and eight unknowns.
- 49422480581: front-door routing and output budgets; 5,998-byte complete selected answer, 900-byte two-row answer with 42 omitted. Existing graph reused.
- 49422295981: live Reach extraction succeeded; initial CodeGraph unsupported file-list operation yielded informational text, not valid JSON. Corrected by using native status + verified DB coverage. Evidence retained.
- 49422618950: fresh native console extraction and graph export succeeded, 19 Gleam modules/939 tagged sites/zero rejected spans, no native Gleam CodeGraph node paths. Harness callback token f was wrong; actual source is fun. Corrected separately against retained output and exact source.
- 49422937905: exact retained source/control recheck and zero-extractor projection reuse; tampered receipt/view and changed scope rejected.

No main merge or change to current production skill. Preserve qualified evidence and add provider capability tests before wider use.
