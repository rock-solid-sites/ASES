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

## 2026-12-20 — Free-plan/kind filtering, provider-native default, and view-time refresh

The deployed Console wrapper is preserved as
`research/provider-registry/usage-console-20261219/falsework-console` (VPS
installation path `/usr/local/bin/falsework-console`). Model catalogues are
now provider-native: OpenCode is optional launcher evidence via
`models launcher opencode`, not the catalogue of record and not required for a
route candidate. The wrapper dispatches `models discover`, `models routes`,
`models find|search|list`, and the bare provider-native `models` view to the
provider-registry scripts.

Default listing is free/taster-plan **and** text/coding only:

- Vaaya: zero-price / `:free` / free-plan metadata only. Provider metadata
  entries are merged for decision/embedding discovery.
- Vercel: live public `availableToFreeTier` catalogue page plus zero-price
  entries; dated local inventory fallback if the page is unavailable.
- Cloudflare: Workers AI free-plan catalogue.
- OpenRouter: free variants only (`:free` / zero price).
- Mistral: live Vibe FREE `/v1/model-catalog?surface=vibe-code` entries where
  `requires` is null; uses the existing Vibe binding for the plan catalogue and
  a separate `mistral_api` binding for the API catalogue.
- Phoenix Grove: conservative observed Taster-included chat models
  (`glm-5.3-flash`, `deepseek-v4.1-flash-1017`, `mimo-v2.6-flash`,
  `hy4-flash`); the wider catalogue is not Taster entitlement.
- NVIDIA/OVHcloud/Cerebras/DeepSeek remain provider-native catalogues with no
  free-plan filter configured.

`--kind text` (default; `coding` aliases text) shows text/coding/chat models.
`--kind decision`, `--kind embedding`, `--kind other`, or `--kind all` require
an explicit kind choice. `--all-plans` disables the free/taster filter for
catalogue audit. `falsework-console models find QUERY --json` searches model
ids/names/aliases across providers with the same defaults and normalized
punctuation matching.

Every search/list refreshes at view time. Discovery records an `update` block
with `refreshed_at`/`last_updated`/`error`; on a failed live fetch it returns
the last cached result marked `stale: true` with the error and last update
time. Discovery caches are private under
`/root/.local/state/ases/resource-solver/model-discovery-cache/`.

`models routes` also attempts scoped usage refresh through the existing
observer/overview stack. Successful refresh replaces cached usage; failed or
stale refresh returns the last cached evidence with `refresh_failed`/`stale`
(or `refresh_unavailable` for unsupported refresh) plus `refresh_error`,
`last_updated`, and `last_known_state`. Failed refresh never counts as a route
candidate. Missing observer adapters (NVIDIA/OVHcloud) report
`no_usage_adapter` and unknown last update time. Vercel, Cloudflare,
OpenRouter, Mistral, Phoenix Grove, and DeepSeek usage adapters refresh live;
Vaaya/Cerebras report `refresh_not_supported`. No inference or spending is
performed, and `admission_authority` remains false.

Bitwarden bindings added on the VPS only (not committed): `vaaya`
(`VAAYA_API_KEY`), `nvidia` (`NVIDIA_NIM_API_KEY`), and `mistral_api`
(`MISTRAL_API_KEY`). Existing `mistral` remains the Vibe credential for the
FREE plan/usage observation. Never commit binding IDs or secret values.

Offline tests: `test_model_discovery_v1.py` (free-plan filters, kinds, cache
fallback, binding/permission checks), `test_model_routes_v1.py` (refresh
success/failure/stale/unsupported timestamps and route-candidate blocking),
`test_route_eligibility_v1.py` (launcher optional), and
`test_model_find_v1.py` (normalized search, stale/error reporting). VPS
readback: all 11 discovery providers execute; default shown counts (text):
Vaaya 7/380, Vercel 128/549, Cloudflare 29/54, OpenRouter 13/448, Mistral
3/51, Phoenix Grove 4/36, Cerebras 3/3 (both bindings), DeepSeek 2/2,
NVIDIA 23/33, OVHcloud 24/33. Route views report per-view update status and
last update time when refresh is unavailable or fails.

Offline suite verification: from `research/provider-registry/`,
`python3 -m unittest discover -s . -p 'test_*.py'` — 177 tests OK.

## Default free-credit catalogue tightening (2026-12-20)

Vercel defaults now require the public `availableToFreeTier=true` model flag; a zero list price by itself no longer implies free-credit eligibility. This yields 126 text models at verification time (previously 128). These are *models offered to free-tier accounts*, not zero-cost inference: paid per-token pricing can consume the account's finite free credits. Account balance, model-specific authorization and admission remain separate. The public-page allowlist is a live read with dated inventory fallback; no entitlement claim is made from the fallback. The unfunded `cerebras-primary` credential is excluded from default cross-provider model views, while the funded `cerebras` account remains. Explicit `--provider cerebras-primary` remains available for diagnostic use without spending. No credential was deleted or changed.
