# Three-track semantic research — qualification 2026-12-13

Independent experiments; not production integration or a replacement analysis engine. Exact source snapshots are the retained phase 4, phase 5 and phase 1 archives, respectively. All instruments execute in disposable GitHub Actions; controller only orchestrates and transfers verified evidence. No model invocation, permanent VPS workload or new service.

## Results

| Track | Run | Result |
|---|---|---|
| Resource identity | [49110461542](https://github.com/rock-solid-sites/ASES/actions/runs/49110461542), resources job | 43 trace events, eight correlated request/reply pairs, distinct processes plus alias, observed overwrite/reset/order. Independent finite model: 800/800 distinct-resource pairs commute; 152/800 same-resource pairs commute; 648 counterexamples. |
| Transformation | Same run, transforms job | Exact source edit of original forwarding function; baseline and correct specialization pass both Erlang and JavaScript; wrong specialization fails both at expected assertion. Restricted source-bound Z3 4.8.12 model: unsat inequivalence, sat wrong-specialization counterexample x=0. |
| CodeGraph native | Same run, codegraph job | Approved v1.6.7/extraction 30, three supported FFI files, 12 nodes/9 edges; seven .gleam files excluded despite complete engine index. Initial generated step failed because normal Gleam 1.19 compilation emits abstract forms, not textual module files. |
| CodeGraph generated | [49110720281](https://github.com/rock-solid-sites/ASES/actions/runs/49110720281) | Documented compile-package --no-beam, nine Erlang files (seven generated + two native), 48 nodes/73 edges, zero parse errors, eight successful untruncated queries. Verified approved digest using pinned authority c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba, no live signer re-attestation. |
| Evidence admission | [49110979538](https://github.com/rock-solid-sites/ASES/actions/runs/49110979538) | All three adapters passed. Seven matching direct function pairs, no selected pair disagreement; one reference distinct from invocation. Three observed resource-specific write-to-read value flows, overwritten write retained, wrong destination/reply rejected. Changed arithmetic and binding invalidate model evidence, unrelated edit preserves only restricted model inputs. |

## Evidence custody

SHA-256 verified original ZIP bytes, archived in evidence/:
- resources.zip: df60e8020c99495354cddfe17cac0b5b5df2b64417a70866a4b3402ad1fedf67 (16675090148)
- transforms.zip: 701387e21f7ce81a9dff8e6aa57fb956e08f5887e8f9b18007c760a6882bf482 (16674189733)
- codegraph-first.zip: 10096c8af094ad48662e7448093c116d55afbe832ef73877bcccccd5fe3fcbee (16674503565)
- codegraph-generated.zip: 7e7e55890c34790a6630d176f49ac26d02c5a9eeffe3718e57e63e6a9ce0db4b (16674886421)
- admission.zip: b826aac3c122f4b474005f3f3a0ed45a132c16e87734c285c616519d10d21ac3 (16674273526)

## Contract boundaries

CodeGraph packet uses generated source identity and line byte spans; explicit lineage binds full original and generated inventories. The comparison with Reach is by selected function identity/module/name/arity, not native call-site byte spans. The absence of a reported callee never establishes independence. Generated compiler operations may differ from source operations; native Gleam extraction remains unqualified.

Resource packet has three verified *observed-run* value flows and run-scoped process identity, exact correlation, source evidence and assumptions. These records are not universal static effect dependencies. The finite model compares action-labelled results and final state; no claim about chronological traces, arbitrary scheduling, failure, or actual runtime commutativity beyond the bounded model.

Transformation receipt keeps source-model inputs, solver output and runtime evidence separate. The restricted bridge checks exact source patterns, binding, body and arithmetic; does not prove the compiler, full program or JavaScript numeric semantics. Reuse is goal/model relative, not graph equality. Unrelated source changes require separate environment/compilation/effect checks for broader claims.

## Next experimental frontier

A capability-aware semantic consumer can now choose providers and combine evidence without flattening uncertainty or representation identity. Next distinguish static allocation/resource candidates from run-specific identities; qualify broader source-to-model translations with independent compiler/solver checks and changes to termination/effects; measure end-to-end analysis plus verification cost. No new central graph, production merge or provider adoption mandated. Reuse the existing research harness and provider-neutral execution contracts.
