# Semantic relationship contract v0.1 — experimental

Purpose: exchange evidence from native compilers, Reach, CodeGraph, and other providers without equating navigation, candidate flows and verification. The source revision is the actual immutable source snapshot, not a mutable branch or the analyzer revision. For generated artifacts, future extension must bind source and generated representation identities. Provider version must be exact. Byte spans are half-open UTF-8 offsets relative to the declared root; provider-specific mapping must be independently qualified.

Relationship kinds distinguish direct invocation, reference, candidate target, unknown target, target-specific foreign binding, effect operation and effect dependency. A resolved declaration is not a points-to proof; a send/receive pair is not a proven communication edge. An unresolved site must remain explicit; no absence or negative independence conclusion follows from missing graph edges. Verified effect dependencies require resource identity and assumptions; those fields alone are not proof. Coverage is specific to provider/scope/target. No cross-provider merge is authorized solely by name matching. Schema and Python validator check admission shape, not source truth, completeness or proof validity. No production integration.

Run: python3 -m unittest -v test_validate (from this directory). JSON Schema is descriptive and the Python validator adds cross-field checks.

