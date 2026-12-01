---
title: Self-hosted Agent Inference Economics — Initial Screening
version: 0.1.0
program: ASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Experimental
canonical_repository: ases
related_documents:
  - docs/research/agent-ecosystem-thread-inventory-2026-12-01.md
last_updated: 2026-12-01
---

# Self-hosted Agent Inference Economics

Flagged by operator on 2026-12-01 from mgabor.hu's remote-agent recommendation in [the November 22–23 thread](https://bsky.app/profile/thebadcode.com/post/3n2wcyc7d3k22). Distinguish always-on remote harness (external inference; what the comment establishes) from colocated self-hosted model inference (additional research question, not attributed to commenter). Objective: price and qualify smaller open-weight models for persistent specialist agents. Do not conflate persistent identity with continuous token generation. Existing orchestration host remains protected; no purchase, deployment or paid inference authorized.

## Initial price and performance observations

Official advertised European Contabo plans: [regional page](https://contabo.com/en-us/locations/europe/), 8 vCPU/24 GB EUR 11.20/month; 16 vCPU/64 GB EUR 29.60/month; VDS M 8 dedicated virtual cores/32 GB EUR 54.40/month. [Hetzner June price adjustment](https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/): CX33 4 vCPU/8 GB EUR 8.49 published price; CX43 8 vCPU/16 GB about EUR 19 (regional/tax treatment must be checked). Snapshot, not checkout quotes; taxes, sustained CPU policy, regional capacity and contract conditions unverified. Shared vCPU cannot be treated as dedicated capacity.

[Third-party November 5 benchmark](https://aihostinglab.com/local-ai/ollama-cpu-performance/): single request, 4096 context, default quantization. CX23 2/4: Llama 3.2 1B 10.3 tok/s, 3B 5.8, 8B OOM. CX33 4/8: 23.2, 13.5, 6.3 (Llama 3.1 8B); CX43 8/16: 37.5, 21.2, 9.7. These are not tested agent throughput or sustained performance. Input processing, KV cache, prompt churn and concurrent tool use matter. No extrapolation of exact rates to other model families.

Candidate matrix (planning RAM incl. OS/runtime overhead, modest context, not verified model-fit guarantee):
- Qwen2.5 0.5B/1.5B, Llama 3.2 1B: 4 GB; simple classification/status/extraction only, compare deterministic baseline. [2-vCPU measured Qwen examples](https://hip.hosting/blog/small-llm-no-gpu-llama-cpp).
- Llama 3.2 3B, Gemma 4 E2B, Qwen3.5 4B: 8 GB preferred; structured routing and bounded summaries; [Gemma model card](https://huggingface.co/google/gemma-4-E2B). 
- Gemma 4 E4B, Llama 3.1 8B, Qwen3.5 9B: 12–16 GB preferred; evaluate constrained tool use/review, not authority enforcement. [Qwen 9B example quantizations](https://huggingface.co/bartowski/Qwen_Qwen3.5-9B-GGUF).
- gpt-oss-20b: 24–32 GB host preferred for headroom; publisher reports 16 GB model memory [model card](https://huggingface.co/openai/gpt-oss-20b). Sparse active parameters do not imply all weights need not fit. Evaluate CPU runtime performance separately; 24 GB GPU a candidate.
- 24 GB GPU marketplace indicative RTX 3090 $0.15–0.16/hour ($109.50–116.80 per 730 hours), not reserved guaranteed availability or full storage/network pricing; [market snapshot](https://vramneeded.com/gpu-prices/), [provider pricing](https://www.runpod.io/pricing). GPU burst may make more economic sense than idle dedicated GPU.

## Economic model

Monthly generated output capacity = decode tokens/s * 2,628,000 seconds * productive utilization. This excludes prefill/idle/tool latency unless included in utilization. Example CX33 8B measured 6.3 tok/s => 16.56M theoretical output tokens per 730 h; 10% utilization => 1.66M, EUR 8.49 / 1.66M = EUR 5.13/M output (not blended inference pricing). CX43 3B 21.2 => 55.71M theoretical, 5.57M at 10%; EUR 19/5.57 = EUR 3.41/M. Never compare rates as same currency without FX and input/cache accounting. Public API reference only, not approved model route: [Qwen3.5 9B](https://openrouter.ai/qwen/qwen3.5-9b) $0.08/M input, $0.13/M output; [gpt-oss-20b](https://openrouter.ai/openai/gpt-oss-20b) about $0.018–0.02/M input, $0.09–0.10/M output in observed listings. 10:1 input/output example Qwen 9B $0.93 per 1M output plus 10M input. Free/subscription approved routes are stronger marginal cost baselines. Value of local inference may be independence, privacy, bounded repeatable cost and availability, not cheaper raw tokens.

## Qualification questions

Use available free disposable CPU compute first; no load tests on current orchestration host. Record model and quantization hash, exact runtime, CPU architecture/SIMD, effective RAM, context, prefill/decode, first token latency, CPU steal/throttling, concurrency, peak RSS, uptime and sustained host policy. Use real read-only specialist tasks: status/receipt extraction, classification, stale state detection, context summarization, tool schema adherence, escalation under uncertainty, adversarial instructions; compare deterministic rules and approved external models. Cost per correct completed work unit, not token throughput alone; do not give a small model enforcement authority. Persistent harness can idle and share one inference server; distinguish continuously available from continuously generating. GPU hourly burst, shared CPU VPS, dedicated CPU/physical host and approved external inference all viable comparison classes. No tested models or host performance guarantees in this note.
