# Console usage checks — builder completion record (2026-12-19)

Base revision: `c08647d` (packet baseline 1149856 plus packet doc commits).
Changes are left uncommitted in the working tree; the coordinator handles
reviewed preservation (no commit or push by builder).

## Changed paths

- `research/provider-registry/deepseek_observation_v1.py` (new): DeepSeek
  `/user/balance` adapter — `parse_balance`, `deepseek_probe`, exact-origin
  guard. Contract verified against https://api-docs.deepseek.com/api/get-user-balance
  (GET `https://api.deepseek.com/user/balance`, Bearer auth, `is_available` +
  `balance_infos` decimal strings).
- `research/provider-registry/live_observation_v0.py`: `PROBE_ADAPTERS` registry
  + `load_probe`; `api.deepseek.com` added to the `get()` origin allowlist;
  `collect()` adapter tasks now registry-driven (mistral behavior unchanged).
- `research/provider-registry/availability_query_v1.py`: `refresh_provider`
  generalized over the registry (binding checks, secret retrieval, lock and
  snapshot persistence shared); `evaluate` DeepSeek `balance` branch; `KNOWN`,
  `TTL` (provisional 300s), `REFRESHABLE` extended.
- `research/provider-registry/usage_overview_v1.py` (new): console usage
  overview — cached read by default (no provider calls), `--provider` scope,
  `--refresh` explicit scoped/all refresh, `--json`; failed refresh yields
  `refresh_failed`, never current cached success.
- `research/provider-registry/bin/ases-resource-usage` (new, executable):
  wrapper following the `ases-resource-availability` convention.
- `research/provider-registry/test_deepseek_observation_v1.py`,
  `test_usage_overview_v1.py` (new): 37 new tests.
- `research/provider-registry/usage-console-20261219/ADAPTER-RECIPE.md` (new):
  recipe for further providers (adapter + one registry entry).

## Test results

`python3 -m unittest discover -s research/provider-registry -p 'test_*.py'`
from the repo root: **146 tests, OK** (109 baseline + 37 new; all 109 baseline
tests pass unchanged). Coverage includes DeepSeek fixtures (valid, zero,
multiple currencies, malformed, denied 401/403/429, stale, failed refresh),
mixed-provider cached overview with no provider calls on the cached path,
scoped refresh preserving other providers, refresh-failure supersession, JSON
and human output, exit codes, and no secret leakage.
`test_next_provider_needs_only_adapter_and_registration` demonstrates a third
provider working through one adapter module plus one registry entry.

## Fresh-session discovery

Discovery seam located: the existing `research/provider-registry/bin/` wrapper
convention. `ases-resource-usage` is discoverable by name alongside
`ases-resource-availability` (verified via `command -v` with `bin/` on PATH)
and the entry point was invoked with wrapper-identical arguments
(`usage_overview_v1.py --state-dir ... --bindings ... --provider deepseek
--json`, exit 0). No parallel discovery registry was created.

## Unresolved limitations (coordinator qualification)

1. No live DeepSeek read-only response was observed by the builder (no
   credentials accessed); actual API readback is the coordinator's
   qualification step.
2. The installed command readback (`/opt/ases-resource-observer/` target and
   PATH deployment of `bin/ases-resource-usage`) is absent in this sandbox;
   wrapper syntax checked, entry point verified directly. Deployment and
   readback remain with the coordinator.
3. DeepSeek account label is `deepseek:credential-scoped`; the endpoint
   returns no identity, so `account_bound` is always False for DeepSeek.
4. `is_available=false` has no documented further semantics; it evaluates as
   `unknown` (reported balances still shown), not as zero or exhausted.
5. DeepSeek freshness TTL is a provisional 300s default, mirroring Mistral.
6. No reset time, used amount, initial limit or overage is reported by the
   DeepSeek endpoint and none is invented.
