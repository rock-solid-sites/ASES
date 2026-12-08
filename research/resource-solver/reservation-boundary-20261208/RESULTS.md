# Reservation launch-boundary qualification — results

Experimental correction against the pinned November 2 Python/SQLite reference; **not deployed, not selected as production runtime**. See PLAN.md for frozen question and exact source pins, and test_launch_boundary.py for independent expected outcomes. ASES-39 owns the qualification. ASES-38 remains the provider-observation work.

## Results
- Original baseline: 95/95 test methods passed (10.249 s), including checkpoint-qualified SIGKILL recovery and simultaneous reservation cases.
- Frozen new tests, unmodified implementation: seven failures, three valid neighboring cases passed. All seven were behavioral assertions, not imports or infrastructure failures.
- Corrected reference: all 10 boundary tests pass; 105/105 combined (9.589 s). These single-run timings are not performance comparisons.
- Five new targeted guard mutations detected, four original targeted mutations detected. See evidence. Toolchain Python 3.13.5, SQLite 3.46.1 on the current Debian 13 VPS, no heavy compilation, real external call, or model inference. The initial optional timing command failed because /usr/bin/time was unavailable; the actual unittest baseline ran successfully.

| Falsifier | Original | Corrected |
| --- | --- | --- |
| Future-dated observation considered fresh | FAIL | PASS |
| Exactly at observation TTL expiry | FAIL | PASS |
| Expiry after acknowledgement before launch | FAIL | PASS |
| Capacity shrink/frozen bucket after acknowledgement | FAIL | PASS |
| Price becomes unknown | FAIL | PASS |
| Price changes while capacity remains sufficient | FAIL | PASS |
| Late provider debit exceeds remaining capacity | FAIL | PASS |
| Fresh unchanged terms | PASS | PASS |
| Like-for-like evidence refresh with sufficient capacity | PASS | PASS |
| Unrelated bucket change | PASS | PASS |

The isolated patch makes freshness half-open; durably binds the claimed meter identity and price/overage terms in the existing RESERVED event; revalidates freshness, freeze, terms, and nonnegative capacity within the same SQLite transaction as LAUNCH_PENDING. No new gateway, table, ledger, provider adapter or model. Existing reservations lacking the new event terms fail closed and require a separate migration/requote decision; they are not grandfathered. Rejected mock launches leave the job authorized and the reservations intact; expiry or explicit cancellation remains available. Like-for-like refreshes and unrelated resource mutations do not force global revocation.

## Boundaries and next step
The Python reference still assumes one account per reservation; it does not prove joint real claims across environment, model and storage accounts. The Rust/SQLite reference has a later local control implementation and property evidence; no fresh Rust replay was performed here. Do not choose an implementation language or duplicate these controls before a source-pinned crosswalk against the later reference and Falsework. The patch is a portable candidate, not a production change or a new canonical policy. No authenticated stop receipts, external commit/launch race elimination, billing enforcement, reset-period crossing, real quota-to-claim conversion, clock rollback/power-loss, or off-host restore qualification. Local percentages and guest headroom remain observations, not authoritative budgets. The operational monitor was not modified. Independent review and CI reproduction remain pending. No auto-switching or paid fallback. Next: validate multi-account claims and the same launch-boundary falsifiers against the more recent Rust reference on an authorized non-VPS build environment, then choose the minimal integration with Falsework.
