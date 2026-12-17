# IF-007 — Individual model-user feedback

These are the original model responses from the exploratory source-tool usability panel and feedback-only continuations. Responses are preserved separately from synthesis; claims in them are not automatically validated. The exercise used actual retained public evidence and a synthetic GitLab policy fixture. No real CI dispatch was allowed. Continuations reconstruct prior visible tool calls and results; they are not exact hidden-state restoration or repeated operational tests. No account identifiers, credentials or private provider records are published here.

| Model | Interaction | Outcome |
| --- | --- | --- |
| [nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free](nemotron-nano-omni.md) | Focused actual source-tool trial | completed |
| [reflection/beam-contributor](reflection-beam.md) | Focused actual source-tool trial | completed |
| [scaledown/toolcall-fast:free](scaledown-toolcall-fast.md) | Feedback-only visible transcript continuation; constrained tool-call feedback sink | feedback_recorded |
| [recursive/flint-v1.1:free](recursive-flint.md) | Feedback-only visible transcript continuation | completed |
| [z-ai/glm-5.3:free](glm-5-3.md) | Feedback-only visible transcript continuation | completed |

| [upstage/solar-mini-4-5-free](upstage-solar-mini.md) | Fresh focused replacement for unavailable Mistral | completed |

## Interpretation boundaries

Nemotron and Reflection Beam used the focused protocol. ScaleDown, Flint and GLM responded to recorded compound interactions after initial incomplete attempts. ScaleDown required a structured feedback sink; GLM emitted pseudo-tool-call markup as text, not an executed tool call. Their original responses are retained without treating self-reported success as operational truth. Flint inaccurately inferred that no dispatch route was possible: the synthetic preflight recommended an ordinary GitLab MCP candidate and declared typed inputs, but did not grant authority. GLM more clearly separated candidacy, authorization and reservation. Its claim of reduced manual work is qualitative. No matched manual baseline or composed Console test exists.

Qwen3.5-9B and GPT-OSS-120B retrieved evidence but their follow-ups were rate-limited; OVH supplied Retry-After about 14.8 days. No verified free alternate exact-model route was established; an attempted alternative Groq read-only check was blocked before execution. Mistral never reached a tool call. These are availability limitations, not evidence of poor usability. No paid fallback. See [parent synthesis](../live-source-tool-panel-2026-12-17.md).

Upstage Solar Mini 4.5 (34B total, 3B active according to the live provider catalogue) completed the fresh replacement trial in 10.605 s with one actual source retrieval and two zero-cost inference responses. It requested a consolidated request-handler-response-consumer trace, complete definitions, explicit omission reasons and log framing. This is a sixth independent model family contributing feedback, not evidence from Mistral. All feedback-only requests are terminal. Private terminal evidence: vps-bootstrap commit 1cb05cff48d051fe12f528fbf27ec5631084e3b3.

## Implementation follow-up

- [Solar Mini — expansion regression](solar-expansion-regression.md): original response from new verified delta operations, not a repeat of the baseline trial.

- [Solar Mini — composed Console smoke](solar-mini-console-smoke.md)
- [Nemotron Lightning — composed Console smoke](nemotron-lightning-console-smoke.md)
