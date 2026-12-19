# Console exposure, 2026-12-19
Installed falsework-console now delegates `usage` to `/usr/local/bin/ases-resource-usage` and `models` to `/usr/local/bin/opencode models`, preserving native arguments and exit codes. Help advertises both. Verified live scoped DeepSeek, Mistral and Codex usage, and native OpenCode catalogue via `falsework-console models --standalone`. No inference used. Catalogue presence is not funding or reasoning qualification. Fresh independent chat discovery remains unverified. Existing desktop/source operations retained. Rollback copy on VPS. To reproduce, add these branches at the beginning of existing main():

```python
if len(sys.argv)>1 and sys.argv[1]=="usage":
    return subprocess.run(["/usr/local/bin/ases-resource-usage",*sys.argv[2:]]).returncode
if len(sys.argv)>1 and sys.argv[1]=="models":
    return subprocess.run(["/usr/local/bin/opencode","models",*sys.argv[2:]]).returncode
```
Update help description accordingly. Native Vibe Console work in separate active job; reconcile entry point before installation. No account identifiers or balances recorded here.

## Provider-native model discovery integration (2026-12-19)

`model_discovery_v1.py` is a read-only, credential-aware provider catalogue adapter. Install beside `live_observation_v0.py` under `/opt/ases-resource-observer/`. The existing `/usr/local/bin/falsework-console` dispatches `models discover` to this script **before** its existing `models` OpenCode branch:

```python
if len(sys.argv)>2 and sys.argv[1:3]==["models","discover"]:
    return subprocess.run(["/usr/bin/python3","/opt/ases-resource-observer/model_discovery_v1.py",*sys.argv[3:]]).returncode
```

Example: `falsework-console models discover --provider cloudflare --json` returns raw catalogue count 54, visible text/embedding count 34, and explicitly false entitlement/inference/admission flags. DeepSeek returns two models; Phoenix Grove returns 36. Cloudflare uses a **separate** private binding `cloudflare_workers_ai` referencing the existing Bitwarden `CLOUDFLARE_WORKERS_AI` secret. Preserve the `cloudflare` binding for account/GraphQL analytics; the dedicated Workers AI credential returned GraphQL errors, while the original token still produced HTTP 200 and a no-usage-report state. Do not commit either private binding or credential IDs. Other native catalogues use their existing provider binding. Cerebras is not integrated yet; the credited Gmail account must be separately routed and qualified. No inference was performed.

This is a first integration slice, not a completed entitlement join, offering/launcher hierarchy or universal provider adapter. Source and install instructions are durable here; VPS installation remains an operational deployment requiring reconciliation with the Console's canonical owning repository.

## Cerebras and regression update

Added `cerebras` (preferred `cerebras_gmail` credential) and `cerebras-primary` (separate `cerebras` credential) to model discovery. The funded Gmail account returned HTTP 200 and the three IDs `gpt-oss-120b`, `qwen-3.8-27b`, `inkling-2-small`; no inference. Both private credential bindings were added on the VPS, without committing IDs or tokens. Four new offline discovery tests pass, including funded-account selection, Cloudflare filtering, private binding permissions and invalid response rejection. Existing full provider-registry suite: 150 tests, one **pre-existing unrelated** error in `test_availability_query_v1.QueryTests.test_unqualified_refresh_has_no_provider_calls` (missing temporary bindings file; Phoenix Grove now registered as refreshable). Do not claim full suite green. Console native provider discovery is an additive command, not Resource Solver admission or a verified funding join.

## Read-only model/usage join

`model_routes_v1.py` adds `falsework-console models routes --provider PROVIDER [--json]` (install beside discovery script and dispatch from Console before native OpenCode models). It combines live native catalogue discovery with **cached-only** `usage_overview_v1.build_overview`, no usage refresh or inference. It keeps the Cerebras Gmail and primary account records separate, does not infer credits from inference success, and reports unknown for absent/stale evidence. All model routes remain unqualified; launcher evidence is explicitly `not_collected`. Four offline route-join tests pass. Next: collect actual launcher evidence and add account-scoped provider-native eligibility; do not promote catalogued models to Solver admission.

## OpenCode launcher catalogue matching

`launcher_evidence_v1.py` invokes the installed native `opencode models --standalone` read-only catalogue, then exactly matches provider-prefixed model IDs. Provider prefixes are explicitly supported for `cloudflare` (`cloudflare-workers-ai`), `deepseek`, and `vercel`; other providers have no inferred launcher support. The Console `models routes` join now includes per-model `launchers` with `invocation_qualified=false`; discovery failures leave launcher state unavailable, never authorized. Live: Cloudflare 18/34 visible models matched; DeepSeek 2/2 matched. Two offline launcher tests added, and the four existing route tests now inject an empty launcher catalogue to avoid accidental live calls. Full provider-registry suite: 156 tests passing. No inference or spending performed.

## Conservative account-scoped eligibility evidence

`route_eligibility_v1.py` classifies each discovered model using cached account usage and exact launcher catalogue matches. The result exposes `funding_evidence`, `launcher_evidence`, `route_candidate`, `model_entitlement_verified=false`, `invocation_qualified=false`, and `admission_authority=false`. A candidate is an informational shortlist only, **not** permission to spend. Stale, unknown, exhausted, or blocked usage never qualifies. Cerebras successful historical inference is not converted into credit balance; the primary 402 account remains separate from the Gmail account. Live DeepSeek check after read-only balance refresh: USD 0.67 remaining, both models candidates, neither admitted. Six new offline tests; full provider-registry suite 162 passing. The installed Console dispatch is still only documented here, not yet reconciled into its owning repository.
