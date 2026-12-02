---
title: ASES Secret Enrollment and Delivery Policy
version: 1.0.0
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

Operator-adopted policy, 2026-12-02. Make human-assisted secret enrollment a single safe local interaction rather than transferring secret values through an agent conversation or requiring the operator to act as a diagnostic shell relay. The rule applies to all credentials and equivalent confidential authentication material, including API keys, machine access tokens, passwords, encryption keys and recovery material. It is provider-independent and supplements the existing task-scoped authority, access and durable custody rules. It does not grant new account access or authorize a particular secret store, privilege, expenditure or credential migration.

## Required procedure

1. **Reuse before reauthentication.** Check the exact intended host, account, credential purpose, approved storage destination and supported authentication status using the smallest non-secret observation. Distinguish interactive password-vault login/unlock, machine credentials and provider sessions. Do not rotate, replace, duplicate or re-enroll a working binding just because the current shell is new.
2. **Prepare everything mechanically.** The agent handles discovery, installation, supported authentication setup, permissions, named binding, local input helper and verification. Prefer a verified existing helper. If a human-held value is genuinely required, give the operator one copyable command to execute in their own trusted terminal. The command contains no secret; it starts a local helper that prompts only after execution. Batch independent missing values as separate labeled hidden prompts in that same invocation when useful. The agent must not supply or receive the value through the conversation.
3. **Enter the value at the prompt, not in the command.** The helper reads from the operator's terminal with echo disabled (or a provider-native secure input facility), accepts the pasted value, and passes it directly to the authorized destination through supported stdin, SDK or native credential-store mechanisms. Do not append the value to a shell command, put it in argv, embed it in a script, transmit it through a model tool call, or capture the credential-bearing terminal. The helper must reject missing/empty input, restore terminal echo on cancellation/error, avoid shell tracing and prevent value-bearing diagnostics. If safe local input is unavailable, stop at the actual constraint and use the provider's trusted authentication/secret-entry UI; do not improvise an insecure relay.
4. **Preserve custody and scope.** Use the approved secret store and the narrowest role necessary for the task (enrollment authority distinct from read-only consumption when applicable). Keep private/personal, development and separately authorized recovery material in their proper access boundaries. Do not infer consent to move personal credentials into a development vault. Protect any necessary host-local bootstrap token or temporary secret file by restrictive permissions at creation, exclusive access and bounded lifetime; use atomic replacement only after validating a replacement, preserve working originals until verified, remove temporary plaintext when no longer needed. Prefer runtime retrieval over persistent host copies; native credential caches may be retained only as required. Avoid placing values in command history, argv, output, logs, transcripts, Git, issue trackers, evidence artifacts or unapproved stores. Do not use broad vault exports to locate one credential.
5. **Verify without disclosure.** Establish successful destination enrollment and the intended consumer's access/scope with a minimal supported non-mutating check (for example, a project/identity check or an authorized provider request). Report only the binding alias, status, applicable scope, and non-secret evidence. Redact account identifiers and confidential metadata according to destination permissions. Credential availability does not itself authorize execution.
6. **Resume and record.** After the operator completes the prompt, the agent resumes routine verification and the parent task. Record non-secret implementation and verification evidence in the owning repository, and the operational checkpoint in the appropriate private Work Notes. Do not repeatedly ask the operator to run troubleshooting commands when the agent has a working control surface. If one credential is blocked, continue separable authorized work.

## Acceptance

A successful enrollment is a verified authorized binding, not a pasted string, exit code alone, or an agent's claim. Test input handling with non-secret canaries before using real values where a new helper is needed: missing input, cancellation/echo restoration, denied destination, successful write and independent readback, no value in history/argv/output/logs, and preservation of a prior working binding on failure. Human input must remain outside model context, including when an agent has administrative access to the target. Native SSO/MFA and user-only approval remain provider-owned interactions. Never manufacture or bypass them to satisfy the one-command preference.

This is adopted procedure, not a claim of automated runtime enforcement. Actual helpers and provider integrations have separate verification obligations. Implementation-specific credential names, account mappings, endpoints and token files belong in authorized private operational records, not this public methodology.
