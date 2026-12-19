# Console usage checks — bounded implementation packet

Operator direction 2026-12-19: reproduce the working Mistral credit check for other providers, expose usage at a glance in the Console. This is a Console capability, not Solver admission or Observer redesign. Reuse working infrastructure in place; no migration, new storage, service separation, or architectural prerequisite. Full Solver integration is deferred; see ../../resource-solver/checkpoint-20261219/INTEGRATION-CHECKPOINT.md only if needed.

## Task

1. Generalize the working Mistral credit check just enough to add another provider without duplicating collection, refresh, or persistence code.
2. Implement DeepSeek balance check as the second reference using the same pattern.
3. Expose a Console usage option listing available balances and usage, with cached read and explicit refresh. Follow the existing Console command conventions; a simple read-only command is sufficient. Do not build a new UI framework or console.
4. Leave a short recipe for adding further providers through an adapter and registration.

## Starting source

Baseline 114985643f21813c08a19d2f86087ab78b7e34b0. Under research/provider-registry, read mistral_observation_v1.py (mistral_probe, parse_whoami, parse_subscription, parse_budget), live_observation_v0.py (get, observation, fetch_secret, collection_lock, save_snapshot, collect), availability_query_v1.py (evaluate, latest_rows, refresh_provider, main), capacity_observation_v1.py and existing tests/bin wrapper. Reuse the existing authenticated read-only transport, private binding, snapshot, freshness and refresh mechanism. Keep Mistral, Codex, VPS and other existing behavior compatible. Existing implementation location does not change Console ownership. Do not move code solely to enforce a conceptual boundary.

## DeepSeek

Verify official https://api-docs.deepseek.com/api/get-user-balance before implementation. Expected GET https://api.deepseek.com/user/balance; is_available and balance_infos containing currency,total_balance,granted_balance,topped_up_balance decimal strings. Contract not yet independently verified. Use existing injected transport and private binding; exact allowed HTTPS origin, no redirects. Preserve granted and purchased balances and separate currencies. Do not invent reset, initial limit, used amount, account identity or overage status. If only credential-scoped balance is available, label it as such. No inference calls.

## Output and correctness

Show provider, balance or usage, currency/unit, reset when known, observation time/freshness and unavailable/error status. Unknown is not zero; stale or failed refresh is not current success; do not aggregate different currencies or accounts. Preserve existing Mistral behavior and distinguish reported from estimated values. Usage display confers no spending authority. Cached overview must not call providers; refresh uses existing mechanisms. No new scheduler, database, service, registry, admission logic or broad provider sweep.

## Completion

Run existing provider-registry regression suite and targeted DeepSeek fixtures (valid, zero, multiple currencies, malformed, denied, stale and failed refresh). Verify mixed-provider overview and scoped refresh, no secret leakage. Demonstrate the next provider can follow the same small adapter pattern. Coordinator verifies actual read-only DeepSeek response and Console command readback before operational acceptance. Record exact revision, test results and any unresolved limitation. No redundant research experiments.

Builder: one sustained Nano high-reasoning run when separately authorized. No arbitrary turn/token cap, no credential inspection, inference beyond the authorized builder run, deployment or push by builder. Coordinator handles live qualification and reviewed remote preservation. Existing sandbox limitations must not be mistaken for enforced isolation. Do not reopen the deferred Solver work.

## Fresh-session discovery acceptance

Expose a discoverable Console usage capability through the existing command/capability discovery mechanism. Proposed CLI: ases-resource-usage, --refresh, --provider mistral, --json; adapt naming to existing conventions. A fresh Chat using the existing VPS execution interface must be able to discover the command and obtain usage without prior conversational context, provider-specific knowledge or Solver/Observer reasoning. Verify actual discovery and command invocation; do not invent a parallel discovery registry. If the existing seam cannot be located, report the exact missing integration rather than claim completion.
