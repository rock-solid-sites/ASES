# Initial verification — 2026-11-29

Scope: local wrapper behavior, not proof validity or unattended delegation. Temporary Chat Linux container with Bash, GNU coreutils 9.7, Git 2.47.3 and Node 22.16.0. No real Lean/Lake/elan/Z3/cvc5 executables on PATH; GitHub DNS resolution failed, so no download or real tool run. Actual TierHive and frontier sessions not accessed.

Tested exact files:
- harness.sh Git blob `74dbfa305309c517d0a1918612fe3b7ddd1872c7`; SHA-256 `941fb05d76242a03b4859d6d59e2c4dd54d3c78ab8214ab245875acaf1c60d4a`.
- test.sh Git blob `e9b51ccabdf1a7bcc79755f67ff91db2b01a0a28`; SHA-256 `c5762f9f509b3b038f3ea9db47e5d6b861d16c461078a95926f4052d7676b54e`.

```text
15 mock-wrapper assertions passed; no real theorem proved
lean    missing
lake    missing
elan    missing
z3      missing
cvc5    missing
git     present git version 2.47.3
timeout present timeout (GNU coreutils) 9.7
sha256sum present sha256sum (GNU coreutils) 9.7
```

Tests cover Bash syntax, mock inventory, input hash and process result, explicit not-qualified semantic status, no overwrite, nonzero exit, wrong Lean version refusal, timeout classification, unknown operation, invalid timeout and missing file. Expected rejection diagnostics were emitted. The fixture files are unexecuted examples with known expected outcomes. Remote readback matched tested Git blobs; no independent model review or runtime security claim. Real CLI integration, proof statement/axiom checking, independent sandbox and actual direct dispatch remain unqualified. No model call, external compute spend or deployment performed.
