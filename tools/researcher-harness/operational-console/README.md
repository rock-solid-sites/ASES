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
