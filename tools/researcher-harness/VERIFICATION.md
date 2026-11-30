---
title: Researcher Harness — Baseline Verification Record
version: 0.1.0
program: ASES
layer: Research
document_type: Research Record
status: Experimental
authority: Derived
canonical_repository: ases
related_documents:
  - tools/researcher-harness/PROJECT.md
  - tools/researcher-harness/ENVIRONMENT.md
last_updated: 2026-11-30
---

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

## Final mock-adapter extension

The extended test suite exercises both SMT adapters against argument-checking mock executables. It preserves an `unsat` result and an `unknown` result without classifying either as verified scientific evidence.

- Final test.sh blob `d1f1af124cbae0e8be647a98906061856062e44e`, SHA-256 `b0559e053164881410984fce0247b360c64a97674ec95987e044833ad080f42c`.
- Actual local output: `19 mock-wrapper assertions passed; no real theorem proved`.
- Final exact remote source: [2d2ab80b](https://github.com/rock-solid-sites/ASES/commit/2d2ab80b233dc6390e32ce5175bc395f4c0d8fd1); both the unchanged wrapper and extended tests match their locally tested blob identities.
- Live Lean, Z3 and cvc5 integration is still not tested. No additional resource expenditure or model execution.
