# Spatial observability and interface modding for ASES

2026-11-30 — ASES-16; WNASES-49; extends [Apollo interaction case study](apollo-interaction-case-study.md). Research only, not adoption or implementation.

## Primary visual evidence

[Why's initial diagram](https://bsky.app/profile/why.bsky.world/post/3n2cqipcoqs2h) and [isometric implementation](https://bsky.app/profile/why.bsky.world/post/3n2dphxinhc2l), 15 Nov 2026. Seven original images in latter retrieved and inspected via ATProto Reader. Author describes custom implementation driven by Grafana, not a Factorio mod. Diagram explicitly distinguishes working/idle/blocked/down; log-scaled belt rates, dashed unmetered edges, resource-specific power lines and numerical units. Isometric interface preserves alert banner, exact inspectable metrics and links, service buildings, storage categories and quantities, failure fire with text, animated utilization. No source repository established for this project, no timing or comparative usability evidence.

## Directly relevant donor candidate

[Local Observer](https://github.com/wnz99/starnet-observer) (MIT per README, extracted from StarNet) was linked in Why's replies. Directly retrieved README (blob 147f919b518edb12f02720d94f68d83816656134), [theme packs](https://github.com/wnz99/starnet-observer/blob/main/docs/theme-packs.md), [controls](https://github.com/wnz99/starnet-observer/blob/main/docs/controls.md) (blob ee9a5419b95aa83cf3c701c6005c1517a2922fe6), [remote hosts](https://github.com/wnz99/starnet-observer/blob/main/docs/remote-hosts.md) (blob fe8fdfd70831e6f8f3b91824e5123e8f32ba0747). Isometric crew/project rooms, remote host ships, mail couriers, verified local transcripts, partial token statistics. Shadow hosts unknown and not controllable; stale observations labelled; courier location follows last evidenced delivery state. Read-only default; opt-in controls validate live target identity. Data-only theme packs reject unknown fields, bound assets and separate decorations/status; fallback default; rebuild/restart required. macOS initial target, Herdr/Codex/Claude integration, Linux CI not proof of live Linux operation; optional controls and privacy boundaries are not validated ASES authority. Bun upgrade side effects noted. Candidate for source/test inspection, not approved dependency; verify assets/license/upstream pin and adapter feasibility.

## Modding precedents

- [FFXIV HUD editing](https://na.finalfantasyxiv.com/uiguide/know/know-hud/hud-layout.html): built-in layouts, scale and placement.
- [Steam Input action layers](https://partner.steamgames.com/doc/features/steam_controller/action_set_layers): contextual semantic binding overrides; conflicts require visible precedence.
- [ElvUI profiles](https://github.com/tukui-org/ElvUI/wiki/export): shareable replacement UI profiles; [WoW secure execution](https://warcraft.wiki.gg/wiki/Secure_Execution_and_Tainting) provides a protected-action analogy, not sufficient ASES security.
- [Factorio API](https://lua-api.factorio.com/latest/) and [blueprint strings](https://wiki.factorio.com/Blueprint_string_format): versioned reusable configuration, mod dependencies/lifecycle. Blueprint is not itself a UI mod.
- [Factorio Access](https://github.com/factorio-access/FactorioAccess): alternate audio/screen reader representation.
- [Grafana Canvas](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/visualizations/canvas/) and [Node Graph](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/visualizations/node-graph/): field-bound visualization and baseline.
- [OpenTelemetry GenAI agent spans](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md): possible telemetry interchange, not authoritative ASES evidence.

## ASES constraints and research hypotheses

[Canonical Execution Engine Vision](../../docs/architecture/Execution%20Engine%20Vision.md), version 2026-11-24.1, blob 2d410a86213664242e395c2bd1aaf6a4051fe1af: durable Work Unit, continuity Attachment Point, replaceable Execution; launch, observed process, accepted effect, publication and finalization distinct. Git retains artifacts, Work Notes operational position, Projektor planning/adoption; no new global database assumed. Kernel-only ISOLATE/CONNECT/ORDER not interface concepts.

Propose separate data-only view definitions, palettes/assets, layout, bindings and notification preferences. All views use source-bound observations, explicit freshness and uncertainty; read-only replay cannot mutate. Typed action catalogue and effect-boundary validation remain independent of layouts. Distinguish dependency, communication, resource and evidence relations; do not animate dependencies as actual traffic. Stable durable work identity must survive executor replacement visually. Use redundant status labels and accessible nonspatial views. Preserve emergency action discoverability and protect against stale targets and imported configuration escalation.

## Next experiment

First inventory actual ASES telemetry, evidence and trace sources; construct redacted source-bound replay including executor replacement, reviewer failure and unknown/rejected effect. Missing signals explicitly unknown. Compare conventional graph/table, 2D spatial process map and isometric view on identical tasks and data; independently compare fixed UI, curated presets and bounded customizable profiles. Measure accuracy, time, false confidence, navigation recovery, enjoyment, render cost and config overhead. Include stale data, unknown message delivery, replacement, shared resource, occlusion, reduced motion, keyboard/screen-reader, import conflicts and malicious packages. No real command dispatch; simulated effect boundary. Next deliverables: donor code/test and license review, minimal adapter feasibility, source-bound replay fixture, test protocol. No adoption or implementation decision from this desk research.
