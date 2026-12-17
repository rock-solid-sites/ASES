# reflection/beam-contributor — original model response

Date: 2026-12-17. Parent: IF-007. Method: Focused actual source-tool trial.

Status: completed. Original response below, retained as model-authored evidence, not independently verified claims or instructions. All task inputs were public or synthetic.

````text
## Triggering from an immutable commit

- `internal/app/pipeline_trigger.go:13` — `Service.TriggerPipeline(ctx, target, revision, workflows)` is the implementation.
- `internal/app/pipeline_trigger.go:49` — `resolvePipelineRevision` handles the immutable-commit case:
  - `internal/app/pipeline_trigger.go:50-51`: if `isFullCommitSHA(revision)` is true, it returns `(revision, "", nil)`, so no local Git checkout/resolution is needed.
  - otherwise it resolves the revision with `s.git.ResolveCommit`.
- `internal/app/pipeline_trigger.go:30-37`: tg connects to the spindle and calls `client.TriggerPipeline` with:
  - `spindle.TriggerPipelineInput.Repo = repoDID`
  - `spindle.TriggerPipelineInput.Event = spindle.ManualTrigger{... SHA: commit, Ref: ref, Workflows: workflows, ...}`
- `internal/app/pipeline_trigger.go:41-45`: the spindle response is mapped into `PipelineTriggerResult`, preserving `response.Pipelines[0]` as `result.Pipeline`.

Trigger response fields:
- Spindle output, `spindle/ci_types.go:128-131` `TriggerPipelineOutput`:
  - `pipelines` (`[]string`)
  - `message` (`string`, omitempty)
- App result, `mcp/src/tgmcp/models.py:432-437` `PipelineTriggerResult`:
  - `pipeline` (`str`)
  - `pipelines` (`list[str]`)
  - `message` (`str`)
  - `commit` (`str`)
  - `workflows` (`list[str]`)

## Streaming logs

- `internal/app/pipeline_logs.go:11` — `Service.PipelineLogs(ctx, target, pipelineID, workflows, onEvent)` is the implementation.
- `internal/app/pipeline_logs.go:24`: it fetches the owned pipeline via `fetchOwnedPipeline`.
- `internal/app/pipeline_logs.go:28-32`: it builds `spindle.SubscribeLogsOptions` with `Repo`, `Workflows`, and `Live: pipelineHasUnfinishedWorkflow(pipeline.Workflows)`.
- `internal/app/pipeline_logs.go:42`: it calls `client.SubscribePipelineLogsWithOptions(ctx, pipelineID, opts, ...)`.
- `spindle/ci_subscribe_pipeline_logs.go:46`: `SubscribePipelineLogsWithOptions` streams events over WebSocket and retries with backoff when `opts.Live` is true.
- `internal/app/pipeline_logs.go:60-79`: spindle control/data events are converted into app-level `PipelineLogControl` and `PipelineLogData`.

Log event fields:
- `mcp/src/tgmcp/models.py:459-464` `PipelineLogEvent`:
  - `type` (`str`)
  - `control` (`PipelineLogControl | None`)
  - `data` (`PipelineLogData | None`)
- `mcp/src/tgmcp/models.py:440-449` `PipelineLogControl`:
  - `workflow` (`str`)
  - `command` (`str | None`)
  - CLI code also reads `status`, e.g. `internal/cli/pipeline_logs.go:87` checks `event.Control.Status == "start"`.
- `mcp/src/tgmcp/models.py:451-457` and `spindle/ci_types.go:145-...` `PipelineLogData`:
  - `step` (`int` / `int64`)
  - `time` (`str`)
  - `stream` (`str`)
  - `content` (`str`)
  - `workflow` (`str`)
- Collected result, `mcp/src/tgmcp/models.py:467-474` `PipelineLogsResult`:
  - `events` (`list[PipelineLogEvent]`)
  - `stop_reason` (`complete`, `timeout`, `event_limit`, `byte_limit`, or `error`)

## TOOL INTERFACE FEEDBACK

What helped:
- The packet included exact file paths and line-numbered spans, which made it possible to cite implementation locations directly.
- It surfaced the relevant trigger and log paths across app, CLI, spindle, and MCP model definitions in one pass.

What was inconvenient or unclear:
- Coverage was partial, so some referenced symbols (for example `isFullCommitSHA`, `fetchOwnedPipeline`, and the full `PipelineLogControl` Go definition) were not fully visible.
- The omitted-candidate list pointed at additional relevant files, but those were not included as evidence, forcing inference for some fields.
- Spans were discontinuous, so reconstructing complete function flow required piecing together fragments.

Additional interface feature or detail I would want on demand:
- Ability to request full files or specific omitted files/symbols in a follow-up retrieval.
- Inclusion of all struct definitions referenced by the returned spans, especially response/event types.
- Explicit indication of which fields are app-level versus spindle/wire-level.

Would I prefer this to manually inspecting the repository?
- For targeted questions, yes: the verified, line-numbered evidence is faster than manual browsing.
- For questions requiring complete type or implementation details, partial coverage makes manual inspection or an expanded retrieval necessary.
````
