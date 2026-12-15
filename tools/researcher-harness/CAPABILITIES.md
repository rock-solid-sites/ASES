# Task-scoped optional capability preparation (experimental)

The controller selects the capabilities required by the particular assignment; a role or model name is not a universal tool allowlist. This is a small extension of the [preparation console](CONSOLE.md), not a new model launcher, credential store, admission service, tool registry or permissions system. Use existing [operation routes](OPERATIONS.md), [instrument requests](INSTRUMENTS.md) and [checkpoint recovery](RECOVERY.md) for delegated work. No agent has to load all connector or plugin descriptions to request a controller operation.

## Controller input and output

After reviewing the existing Console task/evidence view and applicable scope, select only operations that affect the next question. Pass the task ID, role and operation list to `capability-view.mjs` together with a **trusted current native** inventory of selected app/tool/plugin availability, effective configuration and direct MCP registrations. The inventory is a transient projection of existing provider discovery, not a second catalog. Preserve its receipt separately. Example shape (synthetic IDs; no executable authority):

```json
{
  "task": {"id":"example", "role":"researcher", "operations":[
    {"name":"check", "reason":"check the selected theorem", "route":"controller", "reference":"INSTRUMENTS.md#available-operations"},
    {"name":"read", "reason":"retrieve the pinned source", "route":"app-tool", "app":"git_app", "tool":"github.fetch_file"}
  ]},
  "inventory":{"runtime":"codex-cli 0.176.0","complete":true,"receipt":"native-observation-1","directMcp":[],"config":{"features":{"apps":true,"plugins":true}},"apps":[{"id":"git_app","enabled":true,"accessible":true}],"appTools":[{"app":"git_app","tool":"github.fetch_file"}],"plugins":[]}
}
```

`controller` adds no directly exposed optional capability; the reference is to the existing approved route, not a new execution permit. `app-tool` requires the exact connector ID and exact native tool name; `plugin` requires the exact installed enabled `plugin@marketplace` identity. Use separate entries for distinct operations; duplicate selected capability identities collapse. Include only controller-reviewed task-relevant operation descriptions in the researcher-facing view, not the full inventory, plan, model/funding data or launch flags.

```sh
node tools/researcher-harness/capability-view.mjs prepare INPUT.json > PLAN.json
node tools/researcher-harness/capability-view.mjs verify-config PLAN.json OBSERVATION.json
node tools/researcher-harness/capability-view.mjs verify-surface PLAN.json SURFACE.json
node --test tools/researcher-harness/capability-view.test.mjs
```

The plan returns a deterministic argument array for the **existing** native Codex launcher, not a shell command. It never invokes a model, starts a process, edits config, adds apps, changes account bindings or changes approval/sandbox settings. For empty selections, use the qualified invocation-scoped feature switches. For named selections, close the default, narrow explicit existing entries, and allow only exact selected tools/plugins. No silent enabling of a disabled app/plugin or tool policy. Existing per-tool configuration and direct MCP servers require separate qualification/reconciliation; do not replace approval settings or silently expose them. The current adapter intentionally accepts only Codex CLI 0.176.0. Treat a plugin as a package-level capability, not an exact allowlist for every tool inside it. Associated Apps remain separately selected. Provider/system instructions and required safety controls remain intact.

## Separate gates

`verify-config` checks the effective configuration and, for named plugins, the complete installed-plugin enabled-state list. The caller binds the independently obtained `runtime`, `planSha256`, `receipt`, `config`, `directMcp`, `pluginsComplete` and `plugins` observations to the exact launch profile. The output explicitly leaves model-facing exposure unestablished. Do not trust an agent's self-report, a plan digest, a config echo, or a raw MCP catalog as proof of actual availability or permission.

`verify-surface` checks exact optional capability identities against a complete independently obtained **model-facing** inventory (`source: "model-facing-capability-inventory"`, `complete: true`, plan digest, runtime, receipt, `appTools`, `plugins`, `directMcp`). It cannot authenticate the caller's receipt or discover the surface by itself. A raw `mcpServerStatus/list` result is not such an inventory. Require both applicable checks and normal separate launch/admission controls; do not label a partially observed profile as enforced. Actual permission, effect authority, model/funding, scope and session identity remain the owners' existing obligations. If the host cannot produce complete exposure evidence, retain the precise limitation and use the separately qualified profile for bounded tasks, not a general enforcement claim. No auto-broadening fallback.

## Qualification and outstanding work (2026-12-15)

Local Node fixture tests cover exact selection, no-app/no-plugin controller operations, independent plugin selection, missing or disabled capabilities, cross-app aliases, existing settings, configuration drift, raw-inventory rejection and optional-surface discrepancies. They are deterministic contract tests, not live platform enforcement. A native Codex 0.176.0 trial accepted `apps._default.enabled=false`, one explicitly enabled app, `default_tools_enabled=false` and an exact tool-key inline table, and returned correct source through the selected read-only file tool using a strict output schema. A separate native plugin configuration test observed only the selected plugin enabled. The broad server-inventory RPC still reported the full advertised catalog; neither the configuration readback nor a positive call proves all other tools absent. Actual private operational evidence is retained by the controller. No global setting change or frontier-model dispatch is part of this qualification.

Next: wire the prepared selection/readback into the existing Falsework launch composition root (no new dispatcher), qualify exact model-facing exposure and negative controls through the intended session route, and exercise the controller-routed instrument and checkpoint operations in the intended writable Cloud environment. Reapply capability selection at each material task transition and requalify after runtime/config changes. Record observed context and tool-use costs; do not infer a subscription saving from bytes alone.
