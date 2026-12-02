---
title: ASES Secret Enrollment and Delivery Policy
version: 1.1.0
program: ASES
layer: Methodology
document_type: Methodology Specification
status: Active
authority: Canonical
canonical_repository: ases
depends_on:
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
consumed_by:
  - skills/current/compact-prompt/SKILL.md
  - skills/current/workflow-orchestration/SKILL.md
last_updated: 2026-12-02
---

# ASES Secret Enrollment and Delivery Policy

## Purpose and authority

Operator-adopted policy, revised 2026-12-02. Optimize for practical, reliable access to the development stack by authorized agents, without recurring credential-administration work. The operator deliberately accepts broad internal credential availability in the trusted single-operator development environment. This replaces the previous precaution-first enrollment procedure. Do not turn general security preferences into unrequested work or blockers.

## Trusted development environment — default

- Authorized internal agents may use existing reusable development credentials and shared infrastructure. The default is broad development-wide access, not per-agent, per-task, per-host or per-service token fragmentation. Isolated cloud coding environments receive the credentials and interfaces needed for their authorized work; do not infer that an arbitrary external service or public environment is trusted.
- Internal credential visibility is not, by itself, a defect, incident or reason to halt. Do not repeatedly warn about accepted scope, demand redaction between authorized internal components, create extra identities or vault partitions, revoke/rotate working credentials, or introduce encryption, wrappers, access brokers, approval ceremonies or elaborate delivery mechanisms solely for abstract security preferences.
- Prefer the simplest working storage and retrieval mechanism. Existing Bitwarden Secrets Manager is useful as a reusable credential inventory and durable source; it is not a mandate that every internal operation go through a vault lookup. Ordinary protected host-local configuration and credential files, including a private local text file, are acceptable when genuinely more practical. Do not put live credential values into a public repository, published documentation, external logs or an uncontrolled recipient; local/private is not synonymous with public. No migration or duplication of existing secret values is required by this policy.
- Treat credential capability separately from authority to perform a task. A broadly privileged token does not authorize unrelated destructive operations, spending or changes to external systems. Existing development/personal boundaries, external requirements and accepted recovery arrangements remain in force. Do not undo working arrangements just to simplify them on paper.
- Additional precautions must have a specific, credible failure scenario, a proportionate benefit and a practical implementation. Consider actual exposure, consequences, recovery and administrative cost. Unless a concrete material problem arises, continue work with the existing setup; no repeated scope decisions. If an actual external disclosure or compromise occurs, assess its consequences and recommend a targeted response rather than automatic blanket rotation. This is not a claim that a trusted environment is immune to compromise.

## Practical enrollment and delivery

1. **Reuse existing access.** Check whether the intended credential, authenticated session or control interface already works. Do not re-enroll or ask the operator to repeat work merely because a new agent, shell or machine is involved. Keep the established binding and durable retrieval information current.
2. **Automate routine steps.** Agents perform installation, lookup, configuration, enrollment, testing and recovery using available authorized interfaces. Do not use the operator as a shell relay. Use native/provider-supported authentication when appropriate. For genuinely required human-held values, prefer one secret-free local command with an interactive hidden-input prompt or a native credential-entry UI; do not require a new helper when a simpler existing safe path works. Do not request raw values through chat or unnecessarily return them in tool outputs.
3. **Choose the lowest-friction working delivery.** Reuse established vault, local credential configuration, native session or supported programmatic interface as appropriate. Preserve working credentials; do not create duplicates or change grants without a genuine requirement. Avoid unnecessary copies and disclosure outside the authorized working environment. Keep necessary durable recovery material in approved recoverable storage, rather than solely on replaceable compute. Do not expand development access into personal or third-party accounts.
4. **Verify what matters.** Check actual functionality and identity with the smallest meaningful test. Report the outcome and useful non-secret evidence; record genuine limitations. Do not repeat previously passed tests without a material change or actual qualification need. Do not confuse a vault read-only consumer with read-only authority at the downstream provider.
5. **Resume.** Continue authorized independent work if a particular login or consent is blocked. Ask only for the precise human action or material decision that cannot be handled by the agent. Do not require a ceremony or separate qualification campaign for ordinary use of a working credential.

## Acceptance

The credential or existing session must work for the intended authorized operation, and any retained binding/configuration must be recoverable. Human-assisted enrollment should be a minimal interaction. New helpers must handle actual input/verification failure appropriately; do not impose an exhaustive security test suite on an existing supported interface without a specific need. Native SSO/MFA, provider rules and external authorization requirements remain applicable.

This is a governing operational preference for trusted development work, not a runtime guarantee or a relaxation of public/private publication boundaries. Implementation-specific access details and account mappings belong in authorized private records. No live credentials are included in this methodology.
