# Phase 44 terminal results — preference representation and response bias

Run 50052229378, exact execution commit dd071748867de8248f9b41947f7754c36c17efd8, preregistration 3cc8bb3a294b94d2c5967347069cdc71e2fb8a13, fixture SHA256 48ae29931c92091f3b6d12cda9f59f89570c1b5ac32e4e87e43e3a0dca0be860. All four CPU jobs terminal success. 768 observations, 672 fresh, 96 exact prompt/logit observations reused from Phase43; rendered prompt hashes and token counts checked. Independent score.py validates all unique keys, fixture identity, recorded argmax and reuse flags.

| Model | Natural decisive/72 | Typed decisive/72 | Natural robust/18 | Typed robust/18 | Dominant response (all 192) |
|---|---:|---:|---:|---:|---|
| SmolLM2 135M | 37 | 37 | 0 | 0 | last position 174/192 |
| SmolLM2 360M | 36 | 36 | 0 | 0 | last position 192/192 |
| Qwen2.5 0.5B | 35 | 35 | 0 | 0 | letter A 172/192 |
| Qwen3 0.6B | 41 | 40 | 0 | 0 | first position 167/192 |
| Total | 149/288 | 148/288 | 0/72 | 0/72 | |

All open cases correct in both representations (96/96 each; either offered option accepted). Robustness criterion NOT MET by any model. In particular Smol360 is exactly a last-position baseline. Qwen2.5 follows the same label on 70/72 decisive mapping reversal pairs (only 2 semantic-invariant); Qwen3 and Smol135 exhibit strong presentation biases. Natural vs typed objective does not improve aggregate decisive accuracy or all-four robustness. Individual accuracy fluctuations across presentations do not establish semantic comprehension. The causal manipulation separates label and position dependence for this interface; it does not establish model inability in other prompting/generation interfaces or held-out tasks. Reused baseline and same cases, not independent replication; no inference on unfamiliar user data. The deterministic typed-objective comparator can itself select the optimum on these frozen facts; model selection of a letter is not necessary once objective is correctly typed. Objective extraction/confirmation remains a distinct task. No inference for Phase44 on VPS; GitHub standard hosted CPU, no paid model API.
