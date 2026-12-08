# Multi-account reservation source crosswalk (experimental)

ASES-39 / WNASES-61; coordinate with ASES-20 / WNASES-17 ontology cases, not a new ontology, separate allocator or policy approval. Source pin ba0d97904e35d79aa76fbe9815c98537df1c29c3.

## Existing identities and minimum proposed change

The Rust reference already stores one job with many claims, each referring to a globally identified meter; meter records independently identify account, provider, product, period, unit, price/currency; account records have payer, allowed projects and entitlement evidence. No extra meter, payer, job, universal gateway or duplicate reservation substrate is justified.

Proposal.account_id currently identifies the environment account AND all meter accounts. Retain that field as the execution-environment account in an experimental variant, with explicit claim-account authorization derived from authoritative meter bindings (not caller assertion). Use existing project grants and caller grants for each claimed account; these are different constraints. Explicit approved funding/borrowing and provider/route/operation authority must also be represented before production admission. An account credential or a project grant alone cannot authorize inference/spending. A single job transaction must recheck all claims together; no release until corresponding evidence permits it. Currency totals cannot be merged implicitly across currencies or payer budgets. Existing global catalog-version invalidation is conservative and must not be silently relaxed.

## Required source changes before enabling cross-account reservations

- lib.rs validate_proposal (~537): environment account check remains; replace the same-account/provider constraint only with per-meter account identity, entitlement and project grant qualification. Keep all-or-nothing transaction.
- lib.rs validate_launch_current (~676) and acknowledge (~638): recheck all admitted account bindings and grant/funding terms at launch; retain immutable quote/attempt evidence. Model/effort preflight and dispatch belong to Falsework.
- access.rs Policy::authorize (~34–105): quote/reserve currently authorize only Proposal.account_id/project; job, events, timeline, acknowledge, launch_mock, finalize and job-bound observe_usage likewise scope only to that account. Removing the lib.rs same-account guard alone would omit authorization for additional accounts and expose composite job data. Resolve all owner identities; reject callers lacking required authority, or define explicit per-role partial projection with tested non-disclosure. Do not broaden privileges by convenience. The job-bound usage path also needs exact meter ownership and attempt correlation.
- lib.rs observe_usage (~938): currently rejects cross-account job attribution even for a legitimately admitted second account. Preserve external/unattributed actual usage as such; don't silently rewrite history or reject billable evidence merely because a job exceeded its authorization. A separate receipt qualification and attribution rule is needed.
- claims SQL (~400) and balance (~495): already meter-keyed; test atomicity and account isolation rather than replacing schema. job() returns proposal and all meter claims, so composite job reads need an explicit disclosure rule.

## Frozen symbolic cases for next integration experiment

Use synthetic account A (GitHub/core-minutes), B (Phoenix Grove/request units, symbolic NOT claimed provider billing), C (storage/byte-minutes). Independent expected remaining vector: initial (100, 50, 1000), proposed claims (40, 20, 100), successful reservation (60, 30, 900). A claim failure must leave all three at initial balances, with no job or reservation event. Cases:
1. All account/project/caller/route/funding grants present, each fresh, compatible terms: admit all three atomically; replay exact request no double allocation.
2. Missing B caller grant; otherwise same: deny with no side effect and no private balance disclosure.
3. B project grant missing, expired or wrong payer/funding: deny regardless of credentials.
4. C insufficient capacity: reject entire set, preserve all balances; neighboring valid C amount succeeds.
5. After acknowledgement B allowance exhausted or grant changed: no new dispatch; retain reservation pending safe cancel/requote.
6. C or B usage receipt arrives after process ends: retain actual meter-specific evidence; do not equate environment runtime, inference usage or settlement. Test duplicate receipt, wrong attempt and unassigned actual debit separately.
7. Reader/collector scoped only to A cannot read B/C balances or mutate their usage through a composite job; fully authorized neighbor can see appropriate scope.
8. Free/subscription/paid distinction: require separate explicit authorized exposure per payer/currency; zero cash price is not unlimited capacity; unknown allowance or unsupported unit mapping fails closed. No percentage-to-token conversion.

No mixed-account implementation change was made: current same-account restriction is intentional, and the source access model must change together with the reservation model. The Rust CI packet verifies the current negative and valid single-account neighbor; the proposed positive mixed-account cases remain unexecuted. No live accounts, provider calls, model inference or new permission grant.
