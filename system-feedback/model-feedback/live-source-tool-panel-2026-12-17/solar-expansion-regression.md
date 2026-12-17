# Solar Mini 4.5 — expansion regression, 2026-12-17

Fresh context, actual installed CLI delta readback; two explicitly admitted cached targets. One tool-call round with two expansions, one answer round. 18.362 seconds. Not a matched efficiency comparison. Original model response, not independently verified in every detail.

````text
## PipelineLogData (complete Go declaration)

From `spindle/ci_types.go` (file total 159 lines), combining the existing span 141–149 with the newly expanded lines 150–152:

```go
// PipelineLogData is one line of workflow output.
type PipelineLogData struct {
	Step     int64  `json:"step"`
	Time     string `json:"time"`
	Stream   string `json:"stream"`
	Content  string `json:"content"`
	Workflow string `json:"workflow"`
}
```

Line ranges:
- `Step`, `Time`, `Stream` fields: existing evidence, lines **141–149** of `spindle/ci_types.go` (the comment and declaration begin there).
- `Content` and `Workflow` fields: new facts from the expanded span, lines **150–152** (`Content string \`json:"content"\`` and `Workflow string \`json:"workflow"\``).
- The comment `// PipelineLogData is one line of workflow output.` precedes the struct in that span.

Note: the Python model in `mcp/src/tgmcp/models.py` at lines 447–464 is a separate typed interface (`step`, `time`, `stream`, `content`, `workflow`) and does not carry Go JSON tags.

## `spindle.Client.TriggerPipeline` — posting and current vs legacy envelopes

File: `spindle/ci_trigger_pipeline.go`, 26 lines total, fully retrieved (new evidence lines 1–26):

1. **Posting**: the method declares an anonymous wire struct and calls `c.Post(ctx, nsidNotifyEvent, input, &wire)`, wrapping any error as `fmt.Errorf("trigger pipeline: %w", err)` (lines 6–15). The NSID constant `nsidNotifyEvent` is not defined in this file, so its literal value is not known from the supplied evidence.

2. **Wire shape accepted**: the anonymous wire struct has
   - `CI *TriggerPipelineOutput` with JSON tag `"ci"` (lines 8–9), and
   - legacy fields `Pipeline string \`json:"pipeline"\`` and `Message string \`json:"message"\`` (lines 10–11).
   
   The comment on lines 9–10 states: "Older Spindles return one pipeline and its message at the top level."

3. **Current envelope**: if `wire.CI != nil`, it returns `wire.CI` directly (lines 16–18). So the current response is `{"ci": { ... TriggerPipelineOutput ... }}`.

4. **Legacy envelope**: otherwise it builds `&TriggerPipelineOutput{Message: wire.Message}` (lines 19–20) and, if `wire.Pipeline != ""`, sets `output.Pipelines = []string{wire.Pipeline}` (lines 21–23). So a legacy single-pipeline response is wrapped into a one-element `Pipelines` slice.

5. `TriggerPipelineOutput` itself (from `spindle/ci_types.go`, lines 124–132 in the initial packet):
   ```go
   type TriggerPipelineOutput struct {
   	Pipelines []string `json:"pipelines"`
   	Message   string   `json:"message,omitempty"`
   }
   ```

6. **Callers** (`internal/app/pipeline_trigger.go`, lines 30–53): the app calls `client.TriggerPipeline(ctx, spindle.TriggerPipelineInput{Repo: repoDID, Event: spindle.ManualTrigger{...}})`, then maps `response.Pipelines` into `PipelineTriggerResult.Pipelines`, `response.Message` into `Message`, and sets `Pipeline = response.Pipelines[0]` when non-empty (lines 30–50). `TriggerPipelineInput` (lines 90–104 of `ci_types.go`) is `{Repo string \`json:"repo"\`; Event ManualTrigger \`json:"event"\`}`. The `ManualTrigger` fields (`LexiconTypeID`, `Repo`, `SHA`, `Ref`, `Workflows`) appear only in the call site at `internal/app/pipeline_trigger.go` lines 30–53; its definition was not in the supplied evidence.

## What helped / what remained inconvenient about this interface

**Helped:** `expand_source` was precise and useful — the `log_data` target returned exactly the missing three lines (`Content`/`Workflow`) with `complete_requested_range: true`, and the `trigger_wire` target returned the entire 26-line client file, letting me answer both questions without guessing endpoint literals.

**Inconvenient:** the parent packet was only partial, with many `omitted_candidates` (including `spindle/ci_trigger_pipeline.go` itself) and no graph-verified lines, so any behavior outside the returned spans — such as the value of `nsidNotifyEvent`, the definition of `ManualTrigger`, and the actual NSID posted — is unknown. Also, the two expansions only gave line-level deltas, not a full file for the log-data type, so I had to stitch lines 141–152 together across two evidence records.
````
