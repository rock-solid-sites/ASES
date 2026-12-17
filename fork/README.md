# Historical OpenCode fork

The vendored OpenCode v1.18.13 tree was a historical research artifact, not a current ASES runtime requirement.

The relevant engineering findings concern response-body progress and parsed-event stalls, iterator teardown, classification and budgeting of retries, and verification of source behavior against the compiled execution boundary. The historical stack and findings are described in [the reviewed agent-tooling record](../docs/research/agent-tooling-and-permission-enforcement-reviewed.md) and [the workflow topology reasoning record](../docs/research/Workflow%20Topology%20Design%20and%20Reasoning%20Record.md).

Original source provenance:
- [Pinned upstream OpenCode v1.18.13](https://github.com/anomalyco/opencode/tree/a105350812f05f914c768e468559dbd6bd508d8e).
- [Historical ASES vendor snapshot](https://github.com/rock-solid-sites/ASES/tree/30202ba0a526dc18bd7d4b960711d53c3d344e75/fork/opencode-src), including its original license.
- [Recovery commit](https://github.com/rock-solid-sites/ASES/commit/9e898aa107f6fcc4219f5aa1e2ec3330f87f601b).

This record does not authorize using or rebuilding the old fork, imply that historical results apply to current OpenCode releases, or change retention of session data. The removal from the active tree does not rewrite Git history.
