---
title: IF-007 — Live free-model source-tool panel
version: 2026-12-17.1
program: ASES
layer: Research
document_type: Research Finding
status: Draft
authority: Derived
canonical_repository: ases
last_updated: 2026-12-17
---

# IF-007 — Live free-model source-tool panel

Operator request: firsthand feedback from free models varying family, size and capability. Small exploratory trial, not matched efficiency comparison or qualification of the proposed composed Console. Related IF-001, IF-005, IF-006. Private operational evidence: vps-bootstrap commit 53bfc835189c4b1307f38834992f00900e54a319, evidence/2026-12-17-console-usability-panel/.

## Method

Actual retained source packet and receipt readback via installed ases-source, exact public question on tg immutable-commit pipeline triggers and log streaming at Tangled revision e488f8a75f264b33b65595e286b171a207846dbf. Real verified evidence (14,323 JSON bytes; tool result 14,978 bytes); no fresh acquisition or CI dispatch. Route preflight calls execute deployed policy function on a clearly synthetic GitLab project; no actual production admission. A compound pilot requested source answer, preflight and structured feedback together with eight read-only tool actions allowed. A focused protocol separated source retrieval from explicit free-text interface feedback. Protocol differences are confounds. External inference, VPS orchestration only. Anonymous evaluation or exact zero-priced models, no paid fallback, no confidential inputs.

## Observed outcomes

| Model | Actual outcome |
|---|---|
| Nemotron Nano Omni 30B/3B active | Compound: source/receipt, skipped preflight, feedback fields confused with target-code critique. Focused: source retrieval and interface feedback, 20.593 s, 8,064 provider-reported tokens over two calls; omitted log streaming from answer. |
| Reflection Beam Contributor | Focused: source retrieval, substantive answer covering both trigger/log paths, interface feedback, 22.078 s, 8,843 reported tokens, cost and market_cost zero. Exact claims not independently audited in full. |
| Recursive Flint 1.1 (39.8B/2.5B active) | Compound: two source reads, three preflights, one receipt, two rejected narrower queries; eight-action limit reached without final feedback (328.828 s). Focused Vercel attempt successfully retrieved source; final state recorded below. |
| ScaleDown Toolcall Fast (specialized constrained decoder; size unknown) | One source read, five receipt reads, two rejected repository/question variants; eight-action limit reached without feedback (29.566 s). Not a conversational answerer qualification. |
| GLM-5.3 | After definite upstream rate-limit rejection, separate retry obtained source, three preflights and receipt; later HTTP 429 before feedback. |
| Qwen3.5-9B | Corrected catalogue/runtime ID mismatch, obtained source; final feedback and subsequent continuation rejected HTTP 429. |
| GPT-OSS-120B | Source retrieved, subsequent call HTTP 429; focused attempt also rate-limited. |
| Mistral Small 3.2 24B | Corrected catalogue/runtime ID mismatch, then HTTP 429 before tool use. No model behavior result. |

Seven model families retrieved source; two provided substantive interface feedback at initial evidence snapshot. Provider failures are not model failures.

## Firsthand feedback

Nemotron Nano Omni: “The tool saved time by delivering the exact revision and relevant code excerpts; however, because the coverage was incomplete, a manual clone and `git grep` would still be needed for a fully confident understanding.” Requested full file or complete function on demand. This is a preference and limitation of the evaluation surface, not proof a clone is necessary.

Reflection Beam: “The packet included exact file paths and line-numbered spans, which made it possible to cite implementation locations directly.” Requested follow-up retrieval of omitted files or symbols, full referenced struct definitions, and explicit app/wire-level distinction. “For targeted questions, yes: the verified, line-numbered evidence is faster than manual browsing.” No matched timing/token baseline measured.

## Design implications and evaluation

Offer targeted expansion of existing immutable evidence handles by path/range, complete enclosing function/type, or referenced definition, reusing verified source stores with bounded output and authorization. Keep default packet compact, attach minimal verified provenance and scope by default; make deep receipt inspection optional. Normalize equivalent repository identifiers where safe; return actionable scope-denial continuation. Flint's rejected decomposed queries were reasonable and blocked by the fixed-question evaluation harness, not general incompetence. Repeated identical reads reveal a candidate deduplication and unchanged-state signal. Distinguish specialist selectors from answerers or coordinators when Solver assesses role suitability. Do not infer capability from tool schema support alone.

Separate substantive task and feedback prompts; structured output alone did not guarantee correct semantic fields. Compare actual tasks and genuine manual baseline once composed Console exists, including small models, specialists, scope denials, requested expansions, recoveries, actual completed answer, calls/usage and provider failures. Treat expansion as a candidate, not yet implemented. No universal model ranking, efficiency gain, automatic reset, new service, funding or deployment authority claimed.

Focused Flint state at documentation: running.

## Feedback-only continuation — 2026-12-17

The operator requested reattempting unfinished feedback without rerunning the test. Reconstructed visible transcripts, including actual previous tool calls/results, were submitted to the same model routes for feedback only. No new source acquisition, receipt inspection, policy preflight or CI dispatch was performed. This is a new inference from the recorded visible interaction, not exact restoration of hidden model state.

ScaleDown Toolcall Fast returned one feedback-only structured call (HTTP 200). Its original observations include:

> The primary friction was the strict validation on the `repository` parameter format. The initial call using the full URL (`https://tangled.org/...`) succeeded, but subsequent retries using the DID string (`did:plc:...`) were rejected with 'exact public evaluation scope required'.

> ...the `inspect_source_receipt` calls were redundant; calling it multiple times with the same `request_id` yielded identical results without adding value, suggesting the interface could benefit from idempotency checks or a clearer indication that the packet was already processed.

It requested accepting canonical equivalent repository identifiers or giving precise format guidance, and an already-verified signal for duplicate readback. It valued line-numbered evidence and verification, and acknowledged the uncompleted preflight task. The evaluator also required an exact question string; the rejected calls differed in both repository and question, so the individual contribution of each difference was not isolated. Do not attribute the harness restriction to the entire production CLI. The receipt establishes the verified evidence boundary, not complete source coverage. The structured feedback-only sink was deliberately used because this specialist is a constrained tool-call model; this result does not establish general conversational reasoning ability.

Qwen3.5-9B and GPT-OSS-120B feedback-only retries returned HTTP 429 with Retry-After about 1,278,792 seconds (14.8 days); further immediate retries stopped. Initial GLM feedback-only retry returned upstream HTTP 429, Retry-After 5 seconds. The earlier focused Flint attempt had terminated with a remote connection closure after successful source retrieval; the new feedback-only attempt uses its earlier terminal compound transcript instead of repeating that ambiguous request. The fresh Flint continuation and one GLM retry after the indicated interval were still awaiting responses at the follow-up evidence snapshot.

This increases the number of model families providing useful interface feedback to three at this snapshot, and independently supports canonical input normalization and compact default verification status. It does not qualify the composed Console or constitute a matched UX comparison. Raw follow-up evidence preserved privately in vps-bootstrap commit f6d5fcce21e5bb62fc839396434cef864e50ec9e, evidence/2026-12-17-console-usability-panel/followups/. No paid fallback.

## Recovered model responses — 2026-12-17

Flint and GLM feedback-only continuations both completed with HTTP 200 and reported inference cost zero (274.131 s and 198.781 s respectively). Together with ScaleDown, Nemotron and Reflection Beam, this gives five distinct model families providing substantive feedback. [Individual original model responses and disposition](live-source-tool-panel-2026-12-17/README.md) are retained in System Feedback itself, not merely summarized in an operational evidence store.

Flint requested explicit per-file coverage (status, spans, hash, omission reason), bounded expansion of missing definitions, clearer canonical query guidance and clearer separation of preflight candidacy from authorization. Its final route interpretation incorrectly inferred no possible dispatch despite the actual candidate route and declared input. GLM independently requested receipt-chained expansion by file/range, complete enclosing type boundaries and consistent preflight operation fields. It distinguished route candidacy, authorization and reservation; it also noted the missing pinned-input schema inspection. The visible transcript included a text-form pseudo-call to submit_feedback; no such tool was executed in the continuation. Both feedback responses are model-authored and not independent factual audits.

Design priority: (1) keep compact default evidence, support explicit verified expansion against the same immutable source store; (2) distinguish source coverage and omitted candidates from artifact verification; (3) normalize equivalent identifiers within the admitted scope and give precise actionable denials; (4) make route status, authorization and reservation separate typed fields, with explicit candidate transport and declared input compatibility/unknowns; (5) keep preflight output consistent across read/write/dispatch and expose requested input/schema evidence on demand. Preserve scope checks, not a fuzzy authorization matcher. Do not solve feedback by silently increasing every packet or hiding provider-specific constraints.

The original Qwen/GPT-OSS follow-ups remain quota-blocked; do not reissue against the same quota before the provider's Retry-After. No exact free fallback qualified. No original completed tool step was repeated in these continuations. This is exploratory usability feedback rather than a ranking or proof of a new deployed interface.

## Replacement for unavailable initial route

Upstage Solar Mini 4.5 (34B total/3B active) completed one fresh focused trial as a clearly labelled substitute for Mistral, which never reached tool use. One actual retained-source call and two HTTP 200 responses, 10.605 s, reported cost zero. Its [original response](live-source-tool-panel-2026-12-17/upstage-solar-mini.md) adds a request for a consolidated cross-layer capability trace (request type → handler → response type → consumer), full definitions on demand, explicit omission reasons and wire/log framing details. It valued compact cited evidence and partial-coverage disclosure. Six distinct model families now provide useful feedback, eight actually retrieved source. All follow-up requests terminal; Qwen and GPT-OSS feedback remain quota-blocked, Mistral replaced rather than attributed Solar's response. No paid fallback or repeat of completed original tool actions. Private terminal evidence: vps-bootstrap commit 1cb05cff48d051fe12f528fbf27ec5631084e3b3.

## Implemented common requirements — interaction v3

Live-qualified and installed: public evidence-handle expansion (range/file/unique Go or Python declaration), on-demand coverage, explicit verified handle/result status, canonical bare repository DID, duplicate request reuse and pre-dispatch scope checks. Go/Python declaration selection retrieves missing lines within bounded scope, rather than automatically inflating the packet. Preflight schema v2 separates candidate route, authorization, allocation and input compatibility; exact pinned CI declaration names can be inspected, not values or effective configuration. [Worker](https://github.com/rock-solid-sites/ASES/commit/f7611f4b3f04c98cfa52f423af29e159deb099b7); [deployment and evidence](https://github.com/rock-solid-sites/vps-bootstrap/tree/a0339a47a29b4b56670a1851a2590e9f94e3a7ba/cloud-execution/source-representation/interaction-v3); [runbook](https://projektor.rock-solid-sites.com/wiki/source-representation-usage).

Five external runs verified, including the exact previously truncated PipelineLogData Go declaration (three missing lines), omitted trigger file (26 lines), coverage, chained zero delta and bare DID normalization/cache restore. No new target code execution, private publication or VPS indexing. Private and legacy handles are not eligible for expansion yet. Source retention, scope and size caps remain explicit.

Fresh focused model-user regression: [Solar Mini original response](live-source-tool-panel-2026-12-17/solar-expansion-regression.md). Both actual qualified deltas retrieved in one model tool-call round; answer described the missing fields and current/legacy wire envelope, explicitly did not guess the endpoint constant's value. Some citation/comment wording in the response was not independently validated; source-exact retrieval does not prove source-exact answer text. It reported that stitching the original and delta spans remained inconvenient. Candidate follow-up: optional contiguous requested declaration view (versus delta-only) with measured effect on answer quality and context, not automatic larger packets. This is one bounded fresh trial, not matched model-performance evidence. Optional adaptive definition inclusion and cross-layer capability trace remain experiments; Console effect enforcement and Solver reservation integration are not completed.

## Composed Console source-operation smoke — 2026-12-17

The existing Backend Console now exposes a root/admin-only typed source adapter to the installed public source controllers. No new service, grant or separate receipt store. Eight deterministic fixtures passed including concurrent duplicate, lost-response recovery without redispatch, conflicts, foreign/private handle denials, stable reference and invalid-range checks, nonzero read-only observation preservation. Actual public UUID examination run 50035932496: two concurrent submits same request identity produced exactly one workflow and one verified 7,034-byte packet. Two new exact declaration expansions (runs 50036225392 and 50036235347) verified complete Parse and Validate. Older receipts unchanged. Scoped resource/preflight results remain observation/candidate, not authorization or reservation. This is native administrative integration, not a dedicated MCP tool, role-console grant or complete Solver integration.

Fresh-context bounded tool-user trial on the actual retained new operations: [Solar Mini](live-source-tool-panel-2026-12-17/solar-mini-console-smoke.md) and [Nemotron Lightning](live-source-tool-panel-2026-12-17/nemotron-lightning-console-smoke.md). Both invoked examine_source and expanded both needed declarations successfully (three actual calls each, no new provider workflow in replay). Both final responses failed strict requested JSON schema: Solar emitted prose followed by JSON; Nemotron malformed quoting. Solar 18.0 s; Nemotron 34.192 s; four HTTP 200 rounds each, all reported cost zero. Post-hoc exact visible ID pair validation through the same Console recovered 2/2 and 3/3 valid references respectively, not an accepted structured answer or entailment proof.

Exact source adjudication: the 38-byte Parse case strips the first byte unconditionally and checks the middle 36 bytes, ignoring both outer delimiter values. Validate requires opening curly brace and closing curly brace and otherwise returns ErrInvalidBracketedFormat. Nemotron incorrectly claimed square brackets would cause Parse to reject a valid core. Solar distinguished stricter Validate but imprecisely described Parse as stripping a leading brace, not explicitly that neither delimiter is checked. Thus retrieved evidence, valid reference, parseable answer and factual correctness are distinct; not a successful end-to-end answer qualification. Both expressed that complete declarations helped; Solar requested related helper definitions, Nemotron easier single-line navigation. Preserve compact references and avoid forcing every prose answer through a JSON string schema; test a separate typed citation submission/repair path before adoption. Do not force a universal validation loop or auto-include helper definitions.

Model trials are terminal; no paid fallback. Raw model records and exact replay evidence retained privately in vps-bootstrap at c220d9043b8f1ff44ec15468882457597124037f. Existing Console/owner implementation and grant boundary documented separately. No private data supplied to free model endpoints.

## Dedicated MCP and separate citation submission — 2026-12-17

Native Console now supports resolve_citation_batch, with valid siblings retained separately from invalid and unavailable evidence. Four fixture tests passed. Seven opt-in typed tools in existing VPS Control candidate (six adapter fixtures, two exact server stdio bases, ephemeral authenticated HTTP 401 denial and verified packet/partial batch). Existing live tunnel not changed; local protocol acceptance is not actual Chat tool availability or new grants. No new source acquisition or private dispatch. Resource Solver observation remains non-authorizing and nonreservable; do not implement an alternate reservation store.

Original initial model responses: [Solar](live-source-tool-panel-2026-12-17/solar-mini-mcp-citations-initial.md), [Nemotron](live-source-tool-panel-2026-12-17/nemotron-lightning-mcp-citations-initial.md). Both initially paraphrased the replayed question with fixed request identity; scope guard rejected those calls, then exact replay and two definition expansions succeeded. Nemotron validated 2/2 refs in one batch, final prose did not make exact bracket behavior fully explicit. Solar emitted tool markup rather than ordinary prose; do not count transport completion as answer. Replay fixture imposed an avoidable exact-question reconstruction requirement: in normal recovery expose collect by existing handle, not retype original intent. 

Focused follow-ups used the two already-delivered definitions, not rerunning the examination or expansion: [Solar](live-source-tool-panel-2026-12-17/solar-mini-mcp-citations-focused.md), [Nemotron](live-source-tool-panel-2026-12-17/nemotron-lightning-mcp-citations-focused.md). Both validated 2/2 refs (one batch each). Nemotron correctly explained that 38-byte Parse removes first byte unconditionally, checks valid canonical core and ignores final byte, returning (UUID,nil); Validate checks curly braces and returns ErrInvalidBracketedFormat on square brackets. Solar's first sentence said both succeed, contradicting its own correct guard explanation. Do not accept that response. No final JSON requirement; distinct citation tool succeeds while substantive answer remains independently assessable. All four trial records terminal, all reported inference costs zero. Not matched efficiency research or proof of complete model reliability. Raw evidence and recovery code retained in private vps-bootstrap at aac516d60782cae1f5055853e9b2815b4e6599bc. Dedicated live MCP activation, private dispatch and actual Solver admission remain separate owner gates.

## Progressive capability disclosure — 2026-12-17

[Experiment and original responses](live-source-tool-panel-2026-12-17/disclosure/README.md). Operator approved CLI/API-first and focused capability views; dedicated MCP activation deferred. Native source discover deployed with group summaries, exact selected schemas and explicit full catalogue, existing describe/invoke unchanged. Six deterministic tests passed; live public collect/status and private-handle denial verified. Five of six model trials completed all three required operations. Nemotron full timed out; no valid complete paired comparison for that case. Solar full→three selected 38957→16198 reported tokens, Nemotron narrow→three selected 34360→24173; post-hoc third condition, human-selected, one task. More disclosure levels are not intrinsically better: start with a relevant slice and allow broadening. Citation validity and recorded provenance are not upstream source reacquisition or claim entailment. All reported inference costs zero. Exact implementation and full private evidence preserved, no new workflow or new transport.

## Fingerprint Researcher Harness field trial — 2026-12-17

[Full evaluation and original responses](fingerprint-field-trial-2026-12-17/README.md). FP-COMP-01 actual native experiment, mechanically checked Researcher Harness preparation and live source operations plus retained instrument evidence. Six model responses terminal, all zero reported cost; only Solar full and role actually collected all five sources, experiment, manifest and valid citations. Role 45903 vs full 64992 tokens; task 189014 with missing manifest and seven blocked calls. Nemotron incomplete operationally in all views. Some completed answers contain materially wrong conclusions; canonical independently verified domain results separate. Post-hoc compatibility repair replayed four formerly blocked discover calls and proved actual manifest recovery, no new model trial or deployment. Prefer useful task-relevant initial slice with discoverable extensions and actionable recovery rather than compulsory layers or an overly narrow starting view. No claim of general savings, production Researcher Harness integration, new grants or live MCP activation.
