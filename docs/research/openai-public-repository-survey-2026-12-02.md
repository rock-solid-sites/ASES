# OpenAI public repository survey — 2026-12-02

Status: exploratory inventory, not adoption decision or implementation. Scope: 282 public repository names returned by GitHub search (100 + 100 + 82); selected README and manifest inspection only. No runtime tests or exhaustive Git-history audit. All repository URLs below are upstream moving references; deep dives must pin revisions and preserve evidence.

## Operator routing

- Current survey: coordination comparison first (Symphony, codex-plugin-cc, Agents JS, Codex Action); remaining non-control-plane infrastructure and evaluation candidates retained here. Work Notes WNASES-58; related ASES-33 and ASES-35.
- Dedicated Codex control plane: CHATWS-3 / WNCHATWS-15. Recover historical launch evidence, examine supported interfaces and distinguish native sidebar visibility from custom UI and independent local/remote threads. Historical operational metadata remains in authorized private records.
- Unified Workspace: WNCHATWS-16. Cover every plugin/MCP/UI candidate below; preserve independent provider-neutral chat-first architecture and optional runtime adapters.
- Researcher Harness: WNRSRH-6. Review all ASES infrastructure, orchestration and safety/eval candidates for Console applicability, not automatic adoption.

## Coordination priority

| Repository | Initial relevance |
|---|---|
| [symphony](https://github.com/openai/symphony) | Issue-driven autonomous runs; implementation-independent SPEC.md; experimental reference |
| [codex-plugin-cc](https://github.com/openai/codex-plugin-cc) | Cross-harness delegation, adversarial review, session transfer, status, result, cancellation |
| [openai-agents-js](https://github.com/openai/openai-agents-js) | Agent composition, handoffs, execution and lifecycle; source review pending |
| [codex-action](https://github.com/openai/codex-action) | CI execution, privilege control, API-key-dependent example; no paid invocation authorized |

Compare actual state machines, ownership, authority, session identity, failure/recovery, receipts and evidence, with existing ASES and Workspace requirements. Separate reusable mechanisms, optional adapters, gaps and conflicts.

Other coordination candidates: [codex](https://github.com/openai/codex), [codex-security](https://github.com/openai/codex-security), [openai-agents-python](https://github.com/openai/openai-agents-python), [swarm](https://github.com/openai/swarm).

## Infrastructure and programmable environments

- [mcpfs](https://github.com/openai/mcpfs): Rust, Apache-2.0, created 2026-12-01; exposes MCP tools as executable files and resources/skills as readable files through FUSE or virtio-fs. README blob 7da8b1eb23195b003a140dea69f537be4ab2175c. Demo only; mount-time discovery, no interactive OAuth/elicitation, cancellation starts after 5s without response. Read-only mount does not constrain remote write authority. Investigate fixed Builder/Researcher governing environment vs programmable Orchestrator; no kernel guarantees implied.
- [vetu](https://github.com/openai/vetu): Cloud Hypervisor Linux VM tooling, OCI distribution; host virtualization prerequisites untested.
- [fence](https://github.com/openai/fence): GitHub-hosted Linux runner egress lockdown; investigate mechanisms and applicability, not presumed portability.
- [tunnel-client](https://github.com/openai/tunnel-client): private MCP connectivity and Go SDK; service eligibility and authentication not established.
- [codex-universal](https://github.com/openai/codex-universal): reference cloud environment, not identical.
- [orchard](https://github.com/openai/orchard), [tart](https://github.com/openai/tart): Apple Silicon VM orchestration/virtualization; lower immediate deployment fit.

## Unified Workspace candidate coverage

Every entry requires a disposition: [mcp-extensions](https://github.com/openai/mcp-extensions), [plugins](https://github.com/openai/plugins), [openai-mcpkit](https://github.com/openai/openai-mcpkit), [community-plugins](https://github.com/openai/community-plugins), [chatkit-js](https://github.com/openai/chatkit-js), [chatkit-python](https://github.com/openai/chatkit-python), [apps-sdk-ui](https://github.com/openai/apps-sdk-ui), [openai-apps-sdk-examples](https://github.com/openai/openai-apps-sdk-examples), [sign-in-with-chatgpt-devkit](https://github.com/openai/sign-in-with-chatgpt-devkit), [sample-deep-research-mcp](https://github.com/openai/sample-deep-research-mcp).
MCP Extensions documents sidebar entrypoints, composer mentions, file handlers and forms; native Codex task registration is not established. The public plugin marketplace manifests did not identify the historical connector. Codex app-server publicly documents thread/turn lifecycle; native ChatGPT registration remains unverified.

Review packages [plugin-eval](https://github.com/openai/plugins/tree/main/plugins/plugin-eval) (local skill evaluation and token budget), [temporal](https://github.com/openai/plugins/tree/main/plugins/temporal) (development guidance for durable workflows, not engine), [superpowers](https://github.com/openai/plugins/tree/main/plugins/superpowers) (engineering methodology), [product-design](https://github.com/openai/plugins/tree/main/plugins/product-design). [skills](https://github.com/openai/skills) README declares deprecation in favor of plugins.

## Safety/evaluation and research console

Candidate list: [monitorability-evals](https://github.com/openai/monitorability-evals), [frontier-evals](https://github.com/openai/frontier-evals), [model_spec_evals](https://github.com/openai/model_spec_evals), [model_spec_dataset](https://github.com/openai/model_spec_dataset), [evals](https://github.com/openai/evals), [privacy-filter](https://github.com/openai/privacy-filter), [openai-guardrails-js](https://github.com/openai/openai-guardrails-js), [gpt-oss-safeguard](https://github.com/openai/gpt-oss-safeguard), [harmony](https://github.com/openai/harmony), [tiktoken](https://github.com/openai/tiktoken). Compare with Researcher Harness charter, checkpoint/recovery, deterministic instruments, scoped evidence, validation and monitoring; behavioral checks are not formal kernel enforcement. Privacy Filter's on-device PII masking warrants archive evaluation, not automatic publication approval.

Other candidates retained: [openai-cli](https://github.com/openai/openai-cli), [openai-knowledge-retrieval](https://github.com/openai/openai-knowledge-retrieval), [sites](https://github.com/openai/sites), [ads-measurement-pixel-gtm-template](https://github.com/openai/ads-measurement-pixel-gtm-template).

## Qualification

Record pinned source and license, actual mechanisms and tests, direct/partial correspondence, conflicts/gaps, negative results and adoption/defer/reject recommendation. Consult existing research before comparison. No implementation or adoption authorized; use existing qualified instruments when useful. No duplication of dedicated control-plane investigation.
