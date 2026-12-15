// Controller-side task capability projection; never invokes a model or grants authority.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const runtime = 'codex-cli 0.176.0';
const appID = /^[A-Za-z0-9_-]+$/;
const toolID = /^[A-Za-z0-9_.-]+$/;
const pluginID = /^[A-Za-z0-9_-]+@[A-Za-z0-9_-]+$/;
const reserved = new Set(['_default', '__proto__', 'constructor', 'prototype']);
const id = (v, re) => typeof v === 'string' && re.test(v) && !reserved.has(v);
const nonempty = v => typeof v === 'string' && v.trim().length > 0;
const object = v => v && typeof v === 'object' && !Array.isArray(v);
function requireThat(test, reason) { if (!test) throw new Error(reason); }
function keys(v) { return Object.keys(v ?? {}).sort(); }
function same(a, b) { return JSON.stringify([...a].sort()) === JSON.stringify([...b].sort()); }
function canonical(v) {
  if (Array.isArray(v)) return v.map(canonical);
  if (object(v)) return Object.fromEntries(keys(v).map(k => [k, canonical(v[k])]));
  return v;
}
function digest(v) { return createHash('sha256').update(JSON.stringify(canonical(v))).digest('hex'); }
function uniqueRows(rows, label, key) {
  requireThat(Array.isArray(rows), `${label} unavailable`);
  const m = new Map();
  for (const row of rows) {
    requireThat(object(row), `invalid ${label} row`);
    const k = key(row);
    requireThat(k && !m.has(k), `invalid or duplicate ${label} identity`);
    m.set(k, row);
  }
  return m;
}
function entries(table, pattern, label) {
  requireThat(table == null || object(table), `${label} config invalid`);
  const m = table ?? {};
  for (const k of keys(m)) requireThat((k === '_default' || id(k, pattern)) && object(m[k]), `${label} config identity invalid`);
  return m;
}
const toolKey = (app, tool) => `${app}/${tool}`;

// Inputs are coordinator-selected operations plus live native observations, not model claims.
// A controller-routed operation contributes no direct Apps/plugin capability to the model.
export function prepareCapabilities({ task, inventory }) {
  requireThat(object(task) && nonempty(task.id) && nonempty(task.role) && Array.isArray(task.operations), 'explicit task and operations required');
  requireThat(object(inventory) && inventory.runtime === runtime && inventory.complete === true && nonempty(inventory.receipt), 'qualified native inventory required');
  requireThat(object(inventory.config) && Array.isArray(inventory.directMcp) && inventory.directMcp.length === 0 && keys(inventory.config.mcp_servers).length === 0, 'direct MCP configuration not qualified by this adapter');
  const appCfg = entries(inventory.config.apps, appID, 'apps');
  const pluginCfg = entries(inventory.config.plugins, pluginID, 'plugins');
  const apps = uniqueRows(inventory.apps, 'app', x => id(x.id, appID) ? x.id : null);
  const tools = uniqueRows(inventory.appTools, 'app tool', x => id(x.app, appID) && id(x.tool, toolID) ? toolKey(x.app, x.tool) : null);
  const plugins = uniqueRows(inventory.plugins, 'plugin', x => id(x.id, pluginID) ? x.id : null);
  const selectedApps = new Map(), selectedPlugins = new Set(), operations = [], seen = new Set();
  for (const op of task.operations) {
    requireThat(object(op) && nonempty(op.name) && nonempty(op.reason) && !seen.has(op.name), 'unique operation and relevance rationale required');
    seen.add(op.name);
    if (op.route === 'controller') {
      requireThat(nonempty(op.reference) && !('app' in op || 'tool' in op || 'plugin' in op), 'controller operation must reference its existing route only');
    } else if (op.route === 'app-tool') {
      requireThat(id(op.app, appID) && id(op.tool, toolID) && !('plugin' in op), 'exact app/tool required');
      const a = apps.get(op.app), c = appCfg[op.app] ?? {}, t = tools.get(toolKey(op.app, op.tool));
      requireThat(a?.enabled === true && a.accessible === true && t && inventory.config.features?.apps !== false, 'selected app/tool not observed available');
      requireThat((c.enabled ?? appCfg._default?.enabled ?? true) === true && c.default_tools_enabled !== false, 'cannot broaden existing app/tool policy');
      // Do not overwrite an existing per-tool approval/enablement table with a replacement.
      requireThat(keys(c.tools).length === 0, 'existing per-tool settings require separate reconciliation');
      if (!selectedApps.has(op.app)) selectedApps.set(op.app, new Set());
      selectedApps.get(op.app).add(op.tool);
    } else if (op.route === 'plugin') {
      requireThat(id(op.plugin, pluginID) && !('app' in op || 'tool' in op), 'exact plugin required');
      const p = plugins.get(op.plugin);
      requireThat(p?.installed === true && p.enabled === true && inventory.config.features?.plugins !== false && (pluginCfg[op.plugin]?.enabled ?? pluginCfg._default?.enabled ?? true) === true, 'selected plugin not observed enabled');
      selectedPlugins.add(op.plugin);
    } else throw new Error('unknown operation route');
    operations.push({ ...op });
  }
  const argv = [];
  const config = (k, v) => argv.push('-c', `${k}=${v}`);
  if (!selectedApps.size) argv.push('--disable', 'apps');
  else {
    config('apps._default.enabled', 'false');
    for (const a of [...new Set([...keys(appCfg).filter(k => k !== '_default'), ...selectedApps.keys()])].sort()) {
      config(`apps.${a}.enabled`, String(selectedApps.has(a)));
      if (selectedApps.has(a)) {
        config(`apps.${a}.default_tools_enabled`, 'false');
        const members = [...selectedApps.get(a)].sort().map(t => `${JSON.stringify(t)}={enabled=true}`);
        config(`apps.${a}.tools`, `{${members.join(',')}}`);
      }
    }
  }
  if (!selectedPlugins.size) argv.push('--disable', 'plugins');
  else {
    config('plugins._default.enabled', 'false');
    for (const p of [...new Set([...keys(pluginCfg).filter(k => k !== '_default'), ...selectedPlugins])].sort()) config(`plugins.${p}.enabled`, String(selectedPlugins.has(p)));
  }
  const plan = { version: 1, runtime, task: { id: task.id, role: task.role }, operations, inventoryReceipt: inventory.receipt,
    appTools: [...selectedApps].flatMap(([app, names]) => [...names].map(tool => ({ app, tool }))).sort((a,b) => toolKey(a.app,a.tool).localeCompare(toolKey(b.app,b.tool))),
    plugins: [...selectedPlugins].sort(), argv, authority: 'not-authorized-by-console', readiness: 'requires-native-readback' };
  return { ...plan, sha256: digest(plan) };
}

function checkPlan(plan) {
  requireThat(object(plan) && plan.runtime === runtime && plan.authority === 'not-authorized-by-console', 'wrong plan');
  const { sha256, ...body } = plan;
  requireThat(sha256 === digest(body), 'plan digest mismatch');
}
// Actual effective configuration and installed plugin status are separate from the raw tool catalog.
// This validates narrowing, not authorization or what the provider finally exposes to the model.
export function verifyConfiguration(plan, observed) {
  checkPlan(plan);
  requireThat(object(observed) && observed.runtime === runtime && observed.planSha256 === plan.sha256 && nonempty(observed.receipt) && object(observed.config), 'missing or mismatched native readback');
  requireThat(Array.isArray(observed.directMcp) && observed.directMcp.length === 0 && keys(observed.config.mcp_servers).length === 0, 'unqualified direct MCP exposure');
  const appCfg = entries(observed.config.apps, appID, 'apps'), pluginCfg = entries(observed.config.plugins, pluginID, 'plugins');
  const selectedApps = new Set(plan.appTools.map(t => t.app));
  if (!selectedApps.size) requireThat(observed.config.features?.apps === false, 'Apps not confirmed disabled');
  else {
    requireThat(observed.config.features?.apps !== false && appCfg._default?.enabled === false, 'Apps default not confirmed closed');
    for (const a of keys(appCfg).filter(k => k !== '_default')) requireThat(appCfg[a].enabled === selectedApps.has(a), `unexpected app configuration: ${a}`);
    for (const a of selectedApps) {
      const c = appCfg[a];
      requireThat(c?.enabled === true && c.default_tools_enabled === false && object(c.tools), 'selected app missing or broad');
      requireThat(same(keys(c.tools).filter(k => c.tools[k]?.enabled === true), plan.appTools.filter(t => t.app === a).map(t => t.tool)), 'selected app/tool configuration mismatch');
      requireThat(Object.values(c.tools).every(x => object(x) && typeof x.enabled === 'boolean'), 'ambiguous tool setting');
    }
  }
  if (!plan.plugins.length) requireThat(observed.config.features?.plugins === false, 'plugins not confirmed disabled');
  else {
    requireThat(observed.config.features?.plugins !== false && pluginCfg._default?.enabled === false, 'plugin default not confirmed closed');
    for (const p of keys(pluginCfg).filter(k => k !== '_default')) requireThat(pluginCfg[p].enabled === plan.plugins.includes(p), `unexpected plugin configuration: ${p}`);
    requireThat(plan.plugins.every(p => pluginCfg[p]?.enabled === true), 'selected plugin missing from config');
    const list = uniqueRows(observed.plugins, 'installed plugin', x => id(x.id, pluginID) ? x.id : null);
    requireThat(observed.pluginsComplete === true && [...list.values()].every(p => typeof p.enabled === 'boolean' && typeof p.installed === 'boolean'), 'incomplete plugin readback');
    requireThat(same([...list.values()].filter(p => p.enabled).map(p => p.id), plan.plugins) && plan.plugins.every(p => list.get(p)?.installed === true), 'effective plugin selection mismatch');
  }
  return { planSha256: plan.sha256, receipt: observed.receipt, configuration: 'matched', surface: 'not-established', execution: 'not-authorized-by-console' };
}

// A raw MCP inventory, app/list page, configuration receipt or model self-report cannot satisfy this gate.
// The caller must independently obtain a complete *model-facing* observation, if the host supports one.
export function verifySurface(plan, observed) {
  checkPlan(plan);
  requireThat(object(observed) && observed.planSha256 === plan.sha256 && observed.runtime === runtime && observed.source === 'model-facing-capability-inventory' && observed.complete === true && nonempty(observed.receipt), 'model-facing inventory unavailable');
  const apps = uniqueRows(observed.appTools, 'observed tool', x => id(x.app, appID) && id(x.tool, toolID) ? toolKey(x.app, x.tool) : null);
  requireThat(same([...apps.keys()], plan.appTools.map(t => toolKey(t.app, t.tool))) && Array.isArray(observed.plugins) && same(observed.plugins, plan.plugins) && Array.isArray(observed.directMcp) && observed.directMcp.length === 0, 'model-facing optional capability mismatch');
  return { planSha256: plan.sha256, receipt: observed.receipt, surface: 'matched-observed-optional-capabilities', execution: 'not-authorized-by-console' };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const [op, file, other, ...extra] = process.argv.slice(2);
    requireThat(!extra.length && file && ((op === 'prepare' && !other) || (['verify-config','verify-surface'].includes(op) && other)), 'usage: capability-view.mjs prepare INPUT.json | verify-config PLAN.json OBSERVATION.json | verify-surface PLAN.json OBSERVATION.json');
    const read = f => JSON.parse(readFileSync(f, 'utf8'));
    const result = op === 'prepare' ? prepareCapabilities(read(file)) : (op === 'verify-config' ? verifyConfiguration : verifySurface)(read(file), read(other));
    console.log(JSON.stringify(result, null, 2));
  } catch (e) { console.error(e.message); process.exitCode = 2; }
}
