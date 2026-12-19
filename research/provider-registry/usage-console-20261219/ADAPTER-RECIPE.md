# Recipe: adding a provider usage adapter

Adding a further provider to the console usage overview (`bin/ases-resource-usage`)
requires one small adapter module plus one registry entry. Collection, refresh,
locking, secret retrieval and snapshot persistence are shared — do not duplicate
or edit them.

1. **Create the adapter module** `research/provider-registry/<provider>_observation_v1.py`,
   following `mistral_observation_v1.py` / `deepseek_observation_v1.py`:
   - Constants for the exact HTTPS API base, exact request paths and an
     `ALLOWED_HOSTS` set of exact origins (no wildcards, no redirects).
   - A `parse_*(payload)` function that validates the provider-documented
     response and returns a dict or `None` (fail closed; unknown is not zero;
     preserve reported values verbatim, never estimate or aggregate).
   - A `<provider>_probe(transport, ...)` function that emits observation rows
     through the injected `transport(url) -> (status, payload)`. It never
     handles credentials itself and makes no inference calls.
2. **Register it** in `live_observation_v0.py`:

   ```python
   PROBE_ADAPTERS = {
       "mistral": ("mistral_observation_v1", "mistral_probe"),
       "deepseek": ("deepseek_observation_v1", "deepseek_probe"),
       "myprovider": ("myprovider_observation_v1", "myprovider_probe"),  # new
   }
   ```

   The bindings-file key is the provider name: add `"myprovider": "<vault-secret-uuid>"`
   to the private bindings file. This single entry enables both full collection
   (`collect`) and scoped refresh (`refresh_provider`) — qualification is derived
   from the registry at call time.
3. **Allow the exact origin** in `live_observation_v0.get()` (add the host to the
   HTTPS origin allowlist) after verifying the official API contract.
4. **Evaluate it** in `availability_query_v1.py` if it has capacity/balance data:
   add the provider to `KNOWN`, `TTL` (provisional), the evaluate `kind` map, and
   an `evaluate` branch for its data shape (mirror the mistral/deepseek branches).
   Providers without capacity data need no branch — they evaluate as `usage_only`.
5. **Test it**: add `test_<provider>_observation_v1.py` fixtures (valid, zero,
   multiple currencies, malformed, denied, stale, failed refresh) and overview
   cases in `test_usage_overview_v1.py`. Run
   `python3 -m unittest discover -s research/provider-registry -p 'test_*.py'`.

The console command picks the provider up automatically: cached overview
(default, no provider calls), `--provider myprovider` for a scoped cached read,
`--refresh --provider myprovider` for an explicit scoped refresh. No changes to
snapshot storage, locking, the bin wrapper or any UI are needed.

See `deepseek_observation_v1.py` + `test_deepseek_observation_v1.py` +
`test_usage_overview_v1.py` (including `test_next_provider_needs_only_adapter_and_registration`)
as the working second reference.
