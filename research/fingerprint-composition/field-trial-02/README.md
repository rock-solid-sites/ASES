# FP-COMP-02 — native passive detector composition

2026-12-17, ASES-26 / WNASES-33. Experimental follow-up to [FP-COMP-01](../field-trial-20261217/README.md). [Frozen protocol](protocol02.json), [worker pin](https://github.com/rock-solid-sites/ASES/commit/a7f4e369b4576fc44455c2706d907dba47af5842), [successful public CI run 50071494158](https://github.com/rock-solid-sites/ASES/actions/runs/50071494158), [verified artifact receipt](artifact-receipt02.json). Go and Python pins unchanged from FP-COMP-01. Go 1.26.11 native NewFromFile/Fingerprint with pinned go.mod/go.sum; module verification passed. Python 3.12.3 native Wappalyzer.fingerprint using exact checked-out package and fixture dataset, no external dependencies. Public CI, no live sites or browser. No source/upstream modifications or adoption.

## Test design and result

180 frozen synthetic passive observations (Cartesian product 3 x 3 x 5 x 4 header/body states), 22 fixture configurations, 3960 native engine observations each (7920 total). One synthetic technology. Independent donor outputs are the reference; presence comparison is boolean union of the independent positive outputs, version-output comparison is set union of emitted names/versions. Candidate compatible union admits only disjoint header keys and HTML pattern lists, preserves exact patterns, deduplicates identical HTML strings. Same-key scalar conflict rejected by candidate; recursive comparator uses exact extracted Python merge helper in both argument orders; replacement comparator substitutes the entire equal-name record (as previously verified in the Go updater). These comparison transformations are constructed fixtures, not execution of the full sync pipelines. Exact engine outputs and input retained. No assertion of general equivalence across donors or languages.

| Fixture / comparator | Go presence mismatch | Python presence mismatch | Go raw output mismatch | Python raw output mismatch |
| --- | ---: | ---: | ---: | ---: |
| Compatible disjoint union | 0/180 | 0/180 | 0/180 | 0/180 |
| Compatible recursive merge either order | 0 | 0 | 0 | 0 |
| Compatible replacement either order | 40 | 40 | 40 | 40 |
| Conflicting scalar recursive merge either order | 36 | 36 | 36 | 36 |
| Conflicting scalar replacement either order | 36 | 36 | 36 | 36 |
| Disjoint union with divergent versions | 0 | 0 | 30 | 30 |

Exact counterexamples:
- On body alpha-marker without headers, donor A emits Fixture, B emits nothing; replacement A then B misses Fixture. Symmetric beta-marker witness for reverse order.
- On x-mode=b, conflicting recursive A then B misses B's positive result; reverse misses A on x-mode=a.
- Both native detectors reproduce FP-COMP-01 lowercasing witness: raw regex ^\D+$ detects Fixture for ABC and not 123; lowercased ^\d+$ detects Fixture for 123 and not ABC. Actual engine entrypoints, synthetic observations only.
- Version witness observation 62: x-a=yes, body beta-marker. Independent donors emit Fixture:1.2 and Fixture:2.3; both composed detectors output Fixture:1.2 alone. Presence preserved for all 180, yet 30 observations lose competing version evidence. Disjoint observation channels alone do not make a merge lossless.

## Scientific consequence

A claim of composition preservation must define its observable quotient: presence, version, confidence, relationship effects, attribution and retained rule evidence are different. This candidate is compatible only under the tested presence/output criterion for the first fixture. A donor-tagged result projection can preserve both independent outputs and expose conflict, but that is not proof of a general lossless merged native dataset. Preserve source provenance and rule/observation channel identity; don't normalize regex text by lowercasing. Distinguish a conservative union admitted for a limited task from a flattened authoritative tech record.

Next research decision: qualify a provenance-preserving rule representation and explicit conflict/ambiguity outcomes against frozen actual donor-derived observations, with separate native baselines and supported/unsupported channel checks. Add confidence/implication/exclusion/version ordering witnesses and TypeScript native runtime before generalization. Do not infer real-world accuracy or full donor equivalence from this one synthetic corpus. No product, upstream, or architecture adoption. [Machine-readable report](results02/report.json), [manifest](results02/manifest.json), [frozen input](results02/input.json), [Go output](results02/go.json), [Python output](results02/python.json).
