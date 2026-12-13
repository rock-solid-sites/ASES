# Operational role views (experimental)

This small companion to the existing Console preparation profiles composes supplied assignment facts, Observer snapshots and original process notes. It does not replace context preparation, Observer, Resource Solver, PJS or the existing issue channels. No new persistence, scheduler, telemetry acquisition or authority mechanism.

The trusted caller assembles the input from existing, authorized sources: an assignments array with exact id, task, owner and any role-relevant documents/checks; an Observer snapshot with as_of and rows; and original notes with assignment_id, role, ref and body. Pass the trusted observation clock and an appropriate freshness window. Run on the caller side and deliver only the selected result. This is selection, not an access-control boundary.

```sh
jq -c --arg role builder --arg target ASSIGNMENT_ID --argjson now "$(date +%s)" --argjson ttl 90 -f role-console.jq input.json
jq -c --arg role coordinator --arg target '' --argjson now "$(date +%s)" --argjson ttl 90 -f role-console.jq input.json
sh test.sh
```

Builder: own scoped task view and source/checks, its matching observation, and original feedback for that assignment. Use the existing authorized owner issue/channel to submit short original process observations during meaningful work transitions. Preserve note references and text separately from technical verification and acceptance. Do not require a separate reporting ritual.

Coordinator: current assigned scope, existing observation facts (with explicit envelope availability), and original process reports, not a synthesized substitute. Resource Solver eligibility and PJS state remain their owners' facts; no duplication. Unknown and stale facts stay explicit; a result is not acceptance. Use a separate independent synthesis agent at a meaningful wave close.

The projection is read-only; the input adapter, actual delivery, feedback posting, notification and independent synthesis remain to be integrated using existing mechanisms. Synthetic tests cover role separation, preservation of original note content, foreign row exclusion, missing/stale/future coverage, exact identity and duplicate rejection. A private replay of four live campaign rows was also checked; no private operational data is included here. No claim of live agent consumption or independent acceptance.

## Audit correction slice (December 13)

Role selection is not authorization: the trusted caller must assemble only authorized data and must establish exact participant attribution. The builder receives builder-authored original notes for its own selected assignment; coordinator/auditor originals are not forwarded automatically. The coordinator receives originals for its supplied authorized assignment scope and counts unbound notes/rows without exposing their content. This prevents silent omission from the coordinator's input diagnostics; it does not prove that an omitted live report resulted from an identity mismatch. Author role is not a grant. Send explicitly selected relevant instructions through the existing task handoff, not unrestricted peer reports.

The coordinator target argument must be empty; narrow the authorized assignment input at the caller. Observation clocks and TTL use non-negative whole Unix seconds, and TTL is positive. Freshness is half-open: age >= TTL is stale, future timestamps are explicit; caller must normalize source units before projection. Original process notes are historical records with source refs, not live observations: any supplied source timestamp is preserved; missing note timestamps do not prove recency. Assignment and note acquisition/refresh remain the caller's responsibility. No new claim of automated feedback submission, delivery or receipt integration.

Run `sh test-audit-controls.sh` alongside `sh test.sh`. The ten added synthetic controls cover cross-role note omission, coordinator diagnostic counts without leaking foreign contents, no diagnostic spill to builders, half-open freshness, nonempty coordinator target rejection, fractional clock rejection, and existing identity/coverage neighbors. This is a bounded correction to the frozen audited projection, not full Console acceptance or a claim that the third review slot has completed.

## MiMo follow-up

Observation receipts echo evaluation time and TTL and separately state row presence, so an absent row is not concealed by a stale/future envelope. Freshness applies only to the supplied snapshot, not to assignment documents, candidate metadata, original notes, or constituent facts collected at other times. Callers must supply authorized, current inputs; revision-pinned preparation and receipt delivery remain outside this projection. Note identities are unique per assignment and original reference; blank notes and malformed collection elements are rejected. These checks do not grant authority or establish participant identity. Run `sh test-mimo-controls.sh` with the preceding suites. Seven additional synthetic checks passed; all three review families completed on the original frozen target, not this corrected revision. Re-audit and field integration remain outstanding.
