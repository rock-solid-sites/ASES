# Apollo: configurable interaction for ASES Control Plane

Date: 2026-11-29. Scope: ASES-16; case study, not an implementation decision. Work Notes: WNASES-46.

## Evidence

- [Original announcement (2015)](https://christianselig.com/2015/01/announcing-apollo-a-gorgeous-reddit-app-for-iphone/) and [launch review (2017)](https://www.macstories.net/reviews/apollo-a-powerful-modern-reddit-client-for-ios/): familiar native interface, Jump Bar, five gesture contexts with four binding slots each, compact/expanded displays, rapid feedback.
- [Official feature catalogue](https://apolloapp.io/pro-ultra/): configurable gestures, curated themes, GIF scrubbing, saved categories, filtering and live comments.
- [Hailey thread](https://bsky.app/profile/hailey.at/post/3mztjulhailey): anecdotal evidence of attachment to the interaction experience, not causal proof.
- [Reborn changelog](https://github.com/Apollo-Reborn/Apollo-Reborn/blob/main/CHANGELOG.md): v3.3.0 theme builder and import/export.
- [Theme Builder reverse-engineering notes](https://github.com/Apollo-Reborn/Apollo-Reborn/blob/main/docs/theme-builder-RE.md), blob 37d24f8759ba2ea091faddc1977a0b3ff693a750: eighteen hardcoded original theme variants; community customization substitutes palette roles at runtime. Avoid copying this implementation workaround.
- [Native action metadata](https://github.com/Apollo-Reborn/Apollo-Reborn/blob/main/src/ApolloNativeActionMetadata.h), blob 0c3afb3f729b6b8e19feeee40eb820895eb6d814: recovered enum-indexed action labels/icons, not proof of a general external action dispatcher.
- [Reborn #878](https://github.com/Apollo-Reborn/Apollo-Reborn/issues/878) and [accidental collapse reports](https://www.reddit.com/r/apolloapp/comments/juf2lt): input conflict and context-loss risks.
- [Reborn developer notes](https://github.com/Apollo-Reborn/Apollo-Reborn/blob/main/AGENTS.md): existing class-dump headers, Hopper findings, simulator support, no automated test suite reported.
- [ASES execution-engine UI synthesis](synthesis/execution-engine-ui-synthesis.md): multiple projections over shared graph conceptually supported; realistic simultaneous-view performance unbenchmarked.

## Proposed research directions

1. Separate operation semantics from inputs and view presentation. A typed catalogue supplies stable action IDs, target kind, permission and precondition requirements; the authoritative gateway revalidates current target, state and permission. No customization grants authority.
2. Curated defaults, bounded remapping, user templates, and fully custom presentation are distinct levels. Separate style roles, layout, input map, notifications and operational state. Version configuration, preview/reset/import/export and validate accessibility; protect emergency controls, status semantics and explicit confirmation of high-impact actions.
3. Cross-view navigation with stable object references and recoverable history; jump directly to an agent, work unit, artefact, review packet or execution. Distinguish live and historical state; replay is read-only.
4. Fast local feedback distinguishes input receipt from authoritative acceptance and completion. Optional motion, sound and haptics should express actual state transitions, not manufacture progress.
5. Factorio-style spatial projection complements but does not substitute for Apollo-style interaction research. Kernel-only primitives ISOLATE/CONNECT/ORDER are not promoted into UI semantics.

## Falsification experiment

Use identical recorded traces and a simulated command gateway. Compare fixed list/tree + menu, curated presets, and bounded customization. Counterbalance tasks and order; measure time/errors finding a stalled agent, tracing failed review evidence, switching views and resuming context, identifying stale targets, and issuing safe simulated commands. Measure accidental actions, workload, discoverability, recovery, perceived control and enjoyment. Test gesture collisions, stale revisions, disconnection, missing authority, invalid templates, contrast and keyboard-only routes. Reject variants that obscure critical state, bypass permissions or make emergency controls unavailable; measure configuration and testing cost relative to benefit. Evaluate spatial views and feedback separately to avoid confounds.

## Limits

Desk research only. Original binary not decompiled; original client source not available in this study. No live app test, prototype, causal retention evidence or validated ASES implementation. Existing reverse-engineering notes reduce the need for decompilation; use targeted binary investigation only if a specific research question remains unanswered.
