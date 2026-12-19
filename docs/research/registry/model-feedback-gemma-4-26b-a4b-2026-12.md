# Model feedback: Gemma 4 26B A4B (December 2026)

**Status:** Preliminary, task-specific quality evidence; not a general model ranking, autonomous-agent qualification, or dispatch authorization. Consolidated 2026-12-19 from prior operator-session reports; original raw receipts and artifact paths have not been independently reopened in this consolidation. Treat numerical observations as reported, not freshly audited.

**Identity:** Gemma 4 26B A4B, Cloudflare Workers AI and OVHcloud AI Endpoints observations. Vaaya lists `google/gemma-4-26b-a4b-it:free`, which passed a separate basic text inference smoke test on 2026-12-19 (HTTP 200, one choice, 17 tokens). Provider configuration and behavior are not assumed identical.

## Observations

- **2026-12-06, Cloudflare, museum-image reviewer:** Image accepted, but no usable review verdict even on retry. Reported consumption approximately 63.34 neurons. This is a task/harness failure; do not classify as a successful reviewer.
- **2026-12-09, Cloudflare, artwork description:** Reported 22 requests across six artworks; overall 444.22 of 10,000 daily neurons, with Gemma averaging 5.99 neurons/request. Strong visual identification and rejection of material inaccuracies including camel-as-horse, mural-as-textile and prompt-injection cases. Small, non-blind, task-specific sample; overall neuron total is not solely Gemma consumption.
- **2026-12-09, Cloudflare, direct four-image comparison:** Four of four valid Gemma outputs; reported strongest visual accuracy among tested candidates. Gemma approximately 6.32 neurons/request, Qwen approximately 43.82 and Mistral 0/4 valid in that run. Models' runtime/settings and failure modes differed; do not promote to a general model-family ranking.
- **2026-12-09, reasoning configuration:** Reasoning-enabled Gemma exhausted a 1,024-token output cap without producing a final image description. Output-budget/configuration sensitivity, not evidence that all Gemma inference fails.
- **2026-12-09, image-to-prompt task:** Strong winter-landscape and Mughal-miniature prompt-style outputs after objective changed from forensic identification to plausible generation prompts. Do not conflate the two evaluation criteria.
- **2026-12-13, OVHcloud, technical review:** Reported mostly correct, approximately 10.42 seconds, single bounded evaluation. Insufficient for a general technical-review or coding rating.
- **2026-12-19, Vaaya:** `google/gemma-4-26b-a4b-it:free` returned HTTP 200, one choice, 15 prompt and 2 completion tokens; availability only, not a quality test.

## Quality-index interpretation

**Demonstrated:** Promising image description, material visual-error detection and image-to-prompt generation in small, specific trials. **Preliminary:** Bounded technical-review competence. **Known limits:** Unusable verdict on museum review; reasoning-output truncation at 1,024-token limit. **Unrated:** Autonomous coding, tool use, source-code implementation and acceptance-auditor reliability. No blanket production routing authority follows.

**Provenance to reconcile:** Prior operator reports referenced ASES-36 (Dec 6) and AIART-1 (Dec 9); exact underlying receipts, commits and issue contents were not inspected during this write-up. Reconcile against primary artifacts before assigning confidence scores or numerical benchmark status.
