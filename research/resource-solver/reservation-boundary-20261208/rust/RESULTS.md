# Rust reservation boundary comparison — executed results

2026-12-08. ASES-39 / WNASES-61. Source ba0d97904e35d79aa76fbe9815c98537df1c29c3; frozen packet e3ec451562732956b0e44d756ed1690a894c8d97. [CI run 48041080525](https://github.com/rock-solid-sites/ASES/actions/runs/48041080525) succeeded on a standard public GitHub-hosted runner (10:34:23–10:35:29 UTC). No VPS compilation, inference, paid runner or artifact/cache upload. Initial workflow dispatch returned 404 during workflow indexing; the second dispatch was accepted, one run observed. Rust/Cargo 1.100.1. Generated lockfile SHA-256 f8d52c2f51b1c52844c9aae9d75367b5c297eb2b043cb137546ac9d6b8c3cef7, identical before and after patch; not historical dependency equivalence. Selected test evidence and original retrieved log digest retained in evidence/.

| Case | Original | Candidate |
| --- | --- | --- |
| Exact TTL expiry | fail | pass |
| Exact reservation expiry | fail | pass |
| Expired account at mock launch | fail | pass |
| Shifted billing-period forecast at mock launch | fail | pass |
| Future-dated observation | pass | pass |
| Allowance shrink / price change / invalid chargeable price | pass | pass |
| External debit after acknowledgment | pass | pass |
| Valid native intent + replay and valid mock launch | pass | pass |
| Cross-account refusal, atomicity, valid same-account neighbor | pass | pass |

Original control target 48/48. New comparison 5/9 then 9/9, all four preregistered failures reproduced. Corrected control target 48/48, combined 57/57. The native path already checks account expiry and shifted forecast; the mock path did not. Candidate changes inclusive TTL/reservation expiry to half-open and calls the same launch-current validator in mock as native. No change to global catalog invalidation or cross-account restrictions. This is a source-pinned research patch, not a selected runtime or deployed controller.

The Rust source is more mature in account provenance, billing-period coverage, and one-use launch intent than the older Python reference; this is a source/evidence comparison, not a language benchmark or production selection. See MULTI-ACCOUNT-CROSSWALK.md: existing claim/meter schema supports independently identified meters, but current proposal, gateway and attribution rules intentionally require a single account. Do not remove that restriction without qualifying authority, visibility and accounting together.

Not run: full all-targets Rust suite, property generators, native subprocess launch, new mutation tests, independent reviewer panel, mixed-account positive cases, durable external stop/settlement, live admission integration. No private resources involved. Keep operational observer separate.
