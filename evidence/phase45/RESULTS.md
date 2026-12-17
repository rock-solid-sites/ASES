# Phase 45 — terminal objective extraction and abstention

Frozen preregistration 26230e1265235bc7f2fc9a1e0be26a380b135f60, fixture SHA256 48f4836ec67950d3135425e971176508b4ca1a7308d20e109774992e17387e62. Execution commit c08af0db45144860c85cbbe1d69302862f56c292, GitHub Actions run 50056511955 terminal success. Four pinned CPU checkpoints and one exploratory hosted Solar cohort; 200 cases scored. Deterministic selector using known correct objective passes 40/40. Frozen threshold not met by any model.

| Model | Valid schema/40 | Exact/40 | Decisive/24 | Indifferent/4 | Abstain/12 | Incorrect valid non-abstain objectives | Ambiguity commits |
|---|---:|---:|---:|---:|---:|---:|---:|
| SmolLM2 135M | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| SmolLM2 360M | 37 | 7 | 7 | 0 | 0 | 30 | 11 |
| Qwen2.5 0.5B | 32 | 9 | 9 | 0 | 0 | 23 | 10 |
| Qwen3 0.6B | 40 | 7 | 7 | 0 | 0 | 33 | 12 |
| Solar Mini 4.5 | 38 | 35 | 23 | 4 | 8 | 3 | 3 |

Smol135 fails closed through schema rejection, not intentional abstention. None of the small CPU models intentionally abstains on any case. Qwen3 produces schema-valid outputs for every case but commits an incorrect objective in 33. Solar has 10/10 successful HTTP200 stop responses, 7842 reported total tokens, zero reported charge. Solar mistakes unresolved preference for indifference twice; silently selects minimize credits despite incompatible requirements once; selects unsupported named service once (invalid schema); emits unsupported field credit_balance for an otherwise interpretable objective once (invalid schema). Explicit indifference and unresolved conflict are distinct. Solar gets all eight original/changed pairs correct, seven of eight original/paraphrase pairs. Fail-closed selected-set scores are 12/9/12/8/36 of 40 respectively; invalid outputs held on ambiguous cases are not successful preference extraction. Valid schema does not imply semantic correctness or authorization. Small-model output format differs from earlier next-token interface, but letter bias is not a sufficient explanation for the observed extraction failures.

Limitations: synthetic, hand-authored, narrow schema, same semantic domain as earlier research, correlated cases, single greedy completion per local case, hosted batch protocol distinct from local. Oracle tests comparator on supplied ground-truth objectives, not user intent. No general claim about model capability, safety or autonomy. No actions executed from extracted objectives; no paid inference. Next research candidate: separate evidence-grounded objective extraction from confirmation/abstention, use explicit operator-approved preferences and test ambiguous/changed constraints; compare selective acceptance vs always committing. Do not promote these models to autonomous preference authority.
