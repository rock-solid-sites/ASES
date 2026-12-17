# Research: Git Notes for Software Engineering Decisional Provenance & Metadata

**Date:** 2026-06-25  
**Researcher:** Background agent (web-grounded research)  
**Scope:** Background comparison of Git Notes and committed JSON metadata for software engineering provenance. Sources named in the original include Git man pages and documentation, Stack Overflow discussions, archived Atlassian tutorials, LWN references, and archived Pro Git sections. This is historical research, not current repository policy; source claims and platform behavior have not been independently reverified here.

## 1. Architecture & Storage Model

Git Notes store blobs associated with Git objects, usually commits, under a separate notes ref (by default `refs/notes/commits`). Notes do not change the annotated object’s SHA or participate in its signature. Their ref has its own history, and notes are not included in ordinary push/fetch unless configured or explicitly requested.

## 2. Real-World Case Studies & Use Patterns

The research reports historical use and examples, not current adoption recommendations:

### 2.1 GitLab CI/CD Pipeline Metadata (Historical)

The document says GitLab experimented with notes for pipeline status, then moved to database-backed state. It attributes that change to concurrent-write conflicts, risk of losing unreachable notes through garbage collection, and access latency attributed to notes-ref tree traversal in repositories with more than 50,000 annotated commits (pipeline statuses pending/running/passed/failed). The claims are attributed to GitLab issue-tracker documentation circa 2015–2017.

### 2.2 Gerrit Code Review (Annotated Notes)

The research describes historical use of `refs/notes/review` for change metadata, with single-writer semantics and manual ref distribution, and says notes were later replaced as a primary metadata store while the ref remained in some deployments for compatibility. These are historical claims, not verified present-day status.

### 2.3 `git-notes` for Test/Review Sign-off Anecdotal Patterns

Archived accounts were cited for post-merge sign-off annotations, release qualification notes, and attaching test artifacts. The document cautions that embedding binary artifacts can cause repository bloat.

### 2.4 Linux Kernel Mailing List (lore.kernel.org)

The research describes limited local maintainer use of notes for mailing-list links, without pushing those annotations to mainline.

## 3. Limitations & Edge Cases

### 3.1 Default Push/Fetch Behavior (Critical)

Notes refs are not ordinarily pushed or fetched with branch refs. A team must explicitly configure or request a notes refspec to distribute them. Without that, notes may be absent from another clone; unreachable note objects may also be pruned. This distribution gap is a central limitation in the comparison.

### 3.2 Rebase and Amend Behavior

Notes do not automatically follow rewritten commits unless rewrite behavior and the relevant `notes.rewriteRef` are configured. The source emphasizes that the ref configuration is essential and describes `concatenate`, `overwrite`, `cat_sort_uniq`, and `ignore` as rewrite conflict modes. The source describes rebase and amend rewrite defaults as true, but notes.rewriteRef as unset by default; explicitly selecting refs/notes/commits (or a matching glob) is required for notes rewriting. These are historical source claims, not independently reverified settings.

### 3.3 Behavior During `git filter-repo` / `git filter-branch`

The document reports that history-rewriting tools do not preserve or remap notes by default, so notes can become detached from rewritten targets unless the operation explicitly handles notes refs and commit mappings.

### 3.4 Merge Conflicts on Notes Refs

Concurrent note updates can conflict on the notes ref. The research lists `manual`, `ours`, `theirs`, `union`, and `cat_sort_uniq` strategies; automatic side selection can discard data, while manual resolution adds workflow overhead. It characterizes concurrent CI writers as especially problematic.

### 3.5 GitHub / GitLab / Bitbucket UI Support

The source reports that major hosted collaboration platforms do not render Git Notes in their normal interfaces, while describing partial or self-hosted exceptions. For GitHub the source specifically reports no commit-page rendering, search, archive inclusion, or REST/GraphQL access; for GitLab it reports no rendering or API access. Platform capability details may change and were not rechecked. The stated implication is that notes can be difficult for teams to discover and use when their workflow depends on hosted interfaces.

### 3.6 Performance Considerations

The research identifies notes-tree traversal, growth in notes history and blobs, and explicit pruning needs as potential costs. It does not provide benchmark evidence; these are reported considerations rather than measured results.

### 3.7 Security Considerations

Notes are separate objects and are not covered by the annotated commit’s signature. The document flags weak linkage between note authorship and commit authorship and the possibility that someone able to update the notes ref can attach arbitrary content. Notes can also contain binary data.

## 4. Git Notes vs. Committing JSON Files: Comparative Analysis

### 4.1 Comparison Matrix

The research contrasts notes’ SHA-based association and separate ref history with tracked metadata files’ ordinary tree history and familiar file tooling. It argues that files are generally easier to expose through hosted interfaces, fetch with normal branches, read in CI, merge, and sign as part of a commit. Notes can annotate an already-signed commit without changing its SHA, support separate namespaces, and keep ancillary metadata outside the working tree, but require additional transport, rewrite, merge, and team configuration. The comparison is qualitative, not a reported benchmark.

### 4.2 Decision Framework

The document favors notes for narrow ancillary annotations when preserving an existing commit object matters, the toolchain is controlled, and writers/readers can manage the notes ref. It favors committed JSON when visibility, ordinary transport, rewrite resilience, commit-tree signature coverage, standard CI access, or structured querying matter. These are recommendations in the research, not adopted repository policy.

### 4.3 The Hybrid Pattern (If You Must Use Notes)

As a proposed mitigation, the original gives configuration to distribute notes refs and configure rewrite handling, plus a pre-push warning hook. It explicitly notes these measures do not address hosted-platform visibility or history-rewrite risks. This is a proposal, not evidence that the configuration or hook was installed or tested.

## 5. Conclusion

The research concludes that Git Notes are useful for annotating immutable objects without modifying them, but have substantial distribution, visibility, rewrite, merge, and configuration costs. It recommends committed structured metadata for team-wide, auditable provenance workflows, while reserving notes for narrow maintainer or controlled-toolchain use. The source proposes a dedicated .provenance/ or metadata/ directory included in the relevant commit, or metadata linked by a signed tag, rather than detached notes. Including files when creating a commit differs from annotating an already-existing immutable commit. This conclusion is the author’s assessment in background research, not a current repository decision. The original cites historical and archived material, including some links reported as unavailable; present-day source validity and tool behavior remain unverified.
