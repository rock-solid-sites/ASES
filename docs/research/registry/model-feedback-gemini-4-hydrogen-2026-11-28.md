---
title: Gemini 4 Hydrogen / Antigravity CLI feedback — 2026-11-28
program: EDASES
layer: Research
document_type: Research Record
status: Experimental
authority: Derived
canonical_repository: edases
last_updated: 2026-11-28
---

# Gemini 4 Hydrogen — local CLI observations

Source: operator-supplied PowerShell terminal receipts in the 2026-11-28 Gemini/Antigravity CLI evaluation conversation. Sanitized transcription; no local paths, account identifiers or session IDs published. Operator-executed, coordinator inspected; not independently reproduced. Antigravity CLI build/version unknown. Consumer free subscription per operator; exact weekly allowance and actual quota debits unknown. Model IDs are requested route labels, not independent backend attestation.

## Observed invocations

| Requested model / format | Task | Status | Seconds | Input | Output incl. reasoning | Thinking | Total |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| gemini-4-hydrogen-xhigh / JSON | Exact ASES_AGY_OK | SUCCESS | 2.154 | 10091 | 62 | 52 | 10153 |
| gemini-4-hydrogen-low / JSON | Reuse question | SUCCESS | 5.192 | 10110 | 534 | 267 | 10644 |
| gemini-4-hydrogen-xhigh / stream-json | Same reuse question | SUCCESS | 44.944 | 10111 | 8727 | 8464 | 18838 |
| gemini-4-hydrogen-medium / JSON | Exact OK | SUCCESS | 1.854 | 10080 | 25 | 20 | 10105 |

All four successful receipts report one turn and zero cache-read tokens. The intermediate XHigh JSON invocation was started but no terminal receipt supplied; outcome and usage unknown, not counted as a success. Usage is CLI-reported, not a billing or quota receipt. Output-minus-thinking for paired reuse task: 267 vs 263 tokens. XHigh used 31.7x thinking tokens and 8.66x wall time in this single pair; output formats also differ. No controlled causal or generalized quality claim. Around 10k reported input tokens even for trivial requests; exact overhead composition unknown.

Reuse prompt: "Can every deterministic computation be safely reused whenever its explicit inputs are identical? Identify a counterexample and explain the minimum conditions required for safe reuse. Do not use tools. Maximum 200 words."

Both responses identified hidden mutable state, effects and aliasing; Low separately considered failure semantics, XHigh included exceptions under effects. Both proposed overly restrictive minimum conditions for general safe reuse (e.g. effects may be preserved/replayed; relevant equivalence may be established without complete state identity). Coordinator assessment only, no frozen rubric or independent grading; neither demonstrates superior reviewer utility. Higher effort has no established benefit. No ASES substantive adversarial-review task was executed. Do not assign comparative quality scores.

## Harness evidence (not intrinsic model quality)

- Authenticated headless `agy -p ... --model ... --output-format json --print-timeout ...` worked on Windows. Structured status, usage, timing and conversation identifier present.
- Stream-json provided init, delta and final result; one apparent interleaving/malformed line in operator paste; root cause unknown (CLI vs copy/terminal). Final result intact. No general framing guarantee.
- Invalid model `nonexistent-test-model` returned ERROR, finished_reason=error, zero reported turns/tokens; no silent fallback observed. Process exit code not captured.
- One-second XHigh timeout reported ERROR / DEADLINE_EXCEEDED / print_timeout, partial result, retryable=false; conversation ID returned. Zero usage fields in partial receipt are not verified zero consumption. Actual termination, exit code and recovery untested.
- `agy models` listed Hydrogen High/XHigh/Medium, Gemini 3.8 Flash High/Low, Claude Sonnet 4.6, Claude Opus 4.6 Thinking and GPT-OSS 120B Medium. Hydrogen Low worked despite absence from listing. Invalid-model error also listed Hydrogen Low and Flash Medium. Listing does not establish entitlement or execution. Only Hydrogen Low/Medium/XHigh exercised.
- Tool-denial enforcement, Linux/VPS authentication, concurrent isolation, remote dispatch, cancellation and subscription terms not qualified.

## Disposition

Preliminary route evidence; no general model ranking, no paid authorization, no new benchmark. Operator decision: use Low by default for scarce independent reviews on real frozen ASES packets; no higher effort absent decision-relevant evidence. This is a routing decision, not proven quality superiority. Planned shared VPS hosts OpenCode, Codex and Antigravity CLIs, retaining independent authentication and route boundaries; existing ASES-13 owns dispatch/ledger integration. Direct shell/SSH and possible MCP access subject to verification and provider terms; no assertion that third-party agent-driven consumer dispatch is permitted. No implementation or further synthetic calls authorized. See ASES-14 for capability intake and ASES-13 for implementation scope.
