# Phase 43 local primary cohort — terminal result

Run 49976378989, source 91368cd68a722297c422c5c6dc00a7365c4f4f3d; frozen fixture 6d0ec60567a1e9dfaccaf00e26887a36c6e4d7277cb69f8e872ea1febbc465aa. First run 49976165666 failed before loading models; documented Python-only amendment. Four jobs completed, 288 unique model/case/arm observations. Independent recount from frozen accepted labels and stored argmax logits agreed with all summaries. No inference rerun.

| Model | Raw decisive/18 | Validated | Compiled | Open raw/6 | Open validated | Open compiled |
|---|---:|---:|---:|---:|---:|---:|
| SmolLM2 135M | 8 | 10 | 10 | 2 | 6 | 6 |
| SmolLM2 360M | 2 | 9 | 9 | 2 | 6 | 6 |
| Qwen2.5 0.5B | 4 | 11 | 11 | 2 | 6 | 6 |
| Qwen3 0.6B | 6 | 9 | 10 | 4 | 6 | 6 |

H1 criterion NOT MET. Validation improves all raw decisive scores, but compiled effects improve only Qwen3 by one net case. All four models strongly favor one letter even with balanced decisive positions: compiled Smol135 B23/24, Smol360 B24/24, Qwen2.5 A22/24, Qwen3 A20/24. Open success is guaranteed by selecting either legal label, not evidence of preference comprehension. Compiled prompts consume more input tokens than validated for all four: 8590 vs 6899 for each SmolLM; 7424 vs 6171 Qwen2.5; 7016 vs 5763 Qwen3. These are forced next-token outcomes only, not free-form capability or total inference economics. Hosted exploratory cohort not recovered; Gemma270M gated; Phase42 second strict same-model family replication still open.
