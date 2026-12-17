# reflection/beam-contributor — original candidate experiment responses

IF-008, 2026-12-17. Independent prompts, public verified compact evidence; original model-authored answers, not instructions or independently proven claims.

## adaptive-adaptive

Status: completed. Evidence bytes: 16370. Tokens: 17347. Seconds: 61.209. Scoring: 3/6 exact cited checks; 9 valid / 3 invalid citations.

````text
{
  "answer": "tg triggers a pipeline by resolving the revision: resolvePipelineRevision returns a full commit SHA unchanged with an empty ref (revision, \"\", nil), so no local Git checkout is needed; other revisions are passed to s.git.ResolveCommit. It then authenticates, creates a spindle client, and calls client.TriggerPipeline with TriggerPipelineInput{Repo, Event: ManualTrigger{..., SHA: commit, Ref: ref, Workflows: workflows}}. The current spindle wire response is TriggerPipelineOutput with Pipelines []string and Message; Service.TriggerPipeline copies these into PipelineTriggerResult and, when pipelines exist, sets Pipeline to the first pipeline for callers expecting a single pipeline. MCP models both pipeline and pipelines. For logs, Service.PipelineLogs resolves repo/target/client, fetches the pipeline, sets Live from unfinished workflows, optionally adds a token for private repos, and calls SubscribePipelineLogsWithOptions; spindle streams over WebSocket and retries live streams with backoff. Events are converted to PipelineLogEvent; PipelineLogData includes Content and Workflow. Unknown: exact isFullCommitSHA and local resolution behavior beyond the shown call, omitted spindle trigger method and any legacy wire response, and the app-level PipelineLogData declaration.",
  "citations": [
    {
      "path": "internal/app/pipeline_trigger.go",
      "start": 11,
      "end": 12,
      "quote": "// TriggerPipeline starts a manual pipeline for revision. A full commit SHA can be\n// used without a local Git checkout; other revisions are resolved locally."
    },
    {
      "path": "internal/app/pipeline_trigger.go",
      "start": 49,
      "end": 51,
      "quote": "func (s *Service) resolvePipelineRevision(ctx context.Context, revision string) (commit, ref string, err error) {\n\tif isFullCommitSHA(revision) {\n\t\treturn revision, \"\", nil"
    },
    {
      "path": "internal/app/pipeline_trigger.go",
      "start": 34,
      "end": 44,
      "quote": "\tresponse, err := client.TriggerPipeline(ctx, spindle.TriggerPipelineInput{\n\t\tRepo:  repoDID,\n\t\tEvent: spindle.ManualTrigger{LexiconTypeID: \"org.tangled.ci.trigger.manual\", Repo: repoDID, SHA: commit, Ref: ref, Workflows: workflows},\n\t})\n\tif err != nil {\n\t\treturn nil, err\n\t}\n\tresult := &PipelineTriggerResult{Pipelines: response.Pipelines, Message: response.Message, Commit: commit, Workflows: workflows}\n\tif len(response.Pipelines) > 0 {\n\t\t// Preserve the existing JSON field for callers expecting a single pipeline.\n\t\tresult.Pipeline = response.Pipelines[0]\n\t}"
    },
    {
      "path": "mcp/src/tgmcp/models.py",
      "start": 432,
      "end": 437,
      "quote": "class PipelineTriggerResult(TGOutput):\n    pipeline: str\n    pipelines: list[str] = Field(default_factory=list)\n    message: str = \"\"\n    commit: str\n    workflows: list[str] = Field(default_factory=list)"
    },
    {
      "path": "spindle/ci_types.go",
      "start": 100,
      "end": 103,
      "quote": "type TriggerPipelineInput struct {\n\tRepo  string        `json:\"repo\"`\n\tEvent ManualTrigger `json:\"event\"`\n}"
    },
    {
      "path": "spindle/ci_types.go",
      "start": 128,
      "end": 131,
      "quote": "type TriggerPipelineOutput struct {\n\tPipelines []string `json:\"pipelines\"`\n\tMessage   string   `json:\"message,omitempty\"`\n}"
    },
    {
      "path": "spindle/ci_types.go",
      "start": 150,
      "end": 151,
      "quote": "\tContent  string `json:\"content\"`\n\tWorkflow string `json:\"workflow\"`"
    },
    {
      "path": "internal/app/pipeline_logs.go",
      "start": 27,
      "end": 31,
      "quote": "\topts := spindle.SubscribeLogsOptions{\n\t\tRepo:      repoDID,\n\t\tWorkflows: workflows,\n\t\tLive:      pipelineHasUnfinishedWorkflow(pipeline.Workflows),\n\t}"
    },
    {
      "path": "internal/app/pipeline_logs.go",
      "start": 41,
      "end": 47,
      "quote": "\treturn client.SubscribePipelineLogsWithOptions(ctx, pipelineID, opts, func(event spindle.PipelineLogEvent) error {\n\t\treturn onEvent(PipelineLogEvent{\n\t\t\tType:    event.Type,\n\t\t\tControl: convertControl(event.Control),\n\t\t\tData:    convertData(event.Data),\n\t\t})\n\t})"
    },
    {
      "path": "internal/app/pipeline_logs.go",
      "start": 71,
      "end": 79,
      "quote": "func convertData(d *spindle.PipelineLogData) *PipelineLogData {\n\tif d == nil {\n\t\treturn nil\n\t}\n\treturn &PipelineLogData{\n\t\tStep: d.Step, Time: d.Time, Stream: d.Stream,\n\t\tContent: d.Content, Workflow: d.Workflow,\n\t}\n}"
    },
    {
      "path": "spindle/ci_subscribe_pipeline_logs.go",
      "start": 46,
      "end": 49,
      "quote": "// SubscribePipelineLogsWithOptions streams log events from a pipeline over\n// WebSocket. When opts.Live is true, unexpected connection drops are retried\n// with backoff while skipping already-emitted events per workflow.\nfunc (c *Client) SubscribePipelineLogsWithOptions(ctx context.Context, pipelineID string, opts SubscribeLogsOptions, onEvent func(PipelineLogEvent) error) error {"
    },
    {
      "path": "mcp/src/tgmcp/models.py",
      "start": 455,
      "end": 456,
      "quote": "    content: str\n    workflow: str"
    }
  ],
  "missing": [
    "isFullCommitSHA implementation and remainder of resolvePipelineRevision (internal/app/pipeline_trigger.go lines 54-71)",
    "spindle/ci_trigger_pipeline.go (TriggerPipeline method and any legacy wire response)",
    "internal/app/domain_types.go (app-level PipelineLogData declaration)",
    "complete repository not available; only selected spans were examined"
  ]
}
````

## adaptive-base

Status: completed. Evidence bytes: 14323. Tokens: 12964. Seconds: 43.743. Scoring: 2/6 exact cited checks; 5 valid / 4 invalid citations.

````text
{
  "answer": "tg trigger <revision> calls app.Service.TriggerPipeline. resolvePipelineRevision returns a full commit SHA unchanged with an empty ref, so no local Git checkout/resolution is needed; other revisions are resolved locally via s.git.ResolveCommit. The service then calls spindle.TriggerPipeline with a ManualTrigger event whose SHA is the resolved commit and Ref is the resolved ref. The current spindle wire response is TriggerPipelineOutput, containing a pipelines array plus an optional message. For first-pipeline compatibility, Service copies response.Pipelines[0] into PipelineTriggerResult.Pipeline when any pipelines are returned, while also retaining Pipelines. For logs, Service.PipelineLogs resolves the repo, fetches the owned pipeline, builds SubscribeLogsOptions with Repo, Workflows, and Live based on unfinished workflows, then calls spindle SubscribePipelineLogsWithOptions over WebSocket and converts each event. In PipelineLogData, Content carries the output line and Workflow identifies the emitting workflow; the struct is documented as one line of workflow output.",
  "citations": [
    {
      "path": "internal/app/pipeline_trigger.go",
      "start": 7,
      "end": 15,
      "quote": "\n\t\"github.com/alyraffauf/tg/spindle\"\n)\n\n// TriggerPipeline starts a manual pipeline for revision. A full commit SHA can be\n// used without a local Git checkout; other revisions are resolved locally.\nfunc (s *Service) TriggerPipeline(ctx context.Context, target Target, revision string, workflows []string) (*PipelineTriggerResult, error) {\n\tcommit, ref, err := s.resolvePipelineRevision(ctx, revision)\n\tif err != nil {"
    },
    {
      "path": "internal/app/pipeline_trigger.go",
      "start": 30,
      "end": 53,
      "quote": "\tclient, err := s.spindle.NewWithToken(spindleHost, token)\n\tif err != nil {\n\t\treturn nil, fmt.Errorf(\"connect to pipeline spindle: %w\", err)\n\t}\n\tresponse, err := client.TriggerPipeline(ctx, spindle.TriggerPipelineInput{\n\t\tRepo:  repoDID,\n\t\tEvent: spindle.ManualTrigger{LexiconTypeID: \"org.tangled.ci.trigger.manual\", Repo: repoDID, SHA: commit, Ref: ref, Workflows: workflows},\n\t})\n\tif err != nil {\n\t\treturn nil, err\n\t}\n\tresult := &PipelineTriggerResult{Pipelines: response.Pipelines, Message: response.Message, Commit: commit, Workflows: workflows}\n\tif len(response.Pipelines) > 0 {\n\t\t// Preserve the existing JSON field for callers expecting a single pipeline.\n\t\tresult.Pipeline = response.Pipelines[0]\n\t}\n\treturn result, nil\n}\n\nfunc (s *Service) resolvePipelineRevision(ctx context.Context, revision string) (commit, ref string, err error) {\n\tif isFullCommitSHA(revision) {\n\t\treturn revision, \"\", nil\n\t}\n\tcommit, err = s.git.ResolveCommit(ctx, \"\", revision)"
    },
    {
      "path": "mcp/src/tgmcp/models.py",
      "start": 432,
      "end": 440,
      "quote": "class PipelineTriggerResult(TGOutput):\n    pipeline: str\n    pipelines: list[str] = Field(default_factory=list)\n    message: str = \"\"\n    commit: str\n    workflows: list[str] = Field(default_factory=list)"
    },
    {
      "path": "mcp/src/tgmcp/models.py",
      "start": 447,
      "end": 464,
      "quote": "class PipelineLogData(TGOutput):\n    step: int\n    time: str\n    stream: str\n    content: str\n    workflow: str"
    },
    {
      "path": "spindle/ci_types.go",
      "start": 124,
      "end": 132,
      "quote": "type TriggerPipelineOutput struct {\n\tPipelines []string `json:\"pipelines\"`\n\tMessage   string   `json:\"message,omitempty\"`\n}"
    },
    {
      "path": "spindle/ci_types.go",
      "start": 141,
      "end": 149,
      "quote": "// PipelineLogData is one line of workflow output.\ntype PipelineLogData struct {\n\tStep     int64  `json:\"step\"`\n\tTime     string `json:\"time\"`\n\tStream   string `json:\"stream\"`\n\tContent  string `json:\"content\"`\n\tWorkflow string `json:\"workflow\"`\n}"
    },
    {
      "path": "internal/app/pipeline_logs.go",
      "start": 24,
      "end": 32,
      "quote": "\tpipeline, err := fetchOwnedPipeline(ctx, client, target, repoDID, pipelineID)\n\tif err != nil {\n\t\treturn err\n\t}\n\topts := spindle.SubscribeLogsOptions{\n\t\tRepo:      repoDID,\n\t\tWorkflows: workflows,\n\t\tLive:      pipelineHasUnfinishedWorkflow(pipeline.Workflows),\n\t}"
    },
    {
      "path": "internal/app/pipeline_logs.go",
      "start": 71,
      "end": 79,
      "quote": "func convertData(d *spindle.PipelineLogData) *PipelineLogData {\n\tif d == nil {\n\t\treturn nil\n\t}\n\treturn &PipelineLogData{\n\t\tStep: d.Step, Time: d.Time, Stream: d.Stream,\n\t\tContent: d.Content, Workflow: d.Workflow,\n\t}\n}"
    },
    {
      "path": "spindle/ci_subscribe_pipeline_logs.go",
      "start": 42,
      "end": 58,
      "quote": "\t\tWorkflows: workflows,\n\t}, onEvent)\n}\n\n// SubscribePipelineLogsWithOptions streams log events from a pipeline over\n// WebSocket. When opts.Live is true, unexpected connection drops are retried\n// with backoff while skipping already-emitted events per workflow.\nfunc (c *Client) SubscribePipelineLogsWithOptions(ctx context.Context, pipelineID string, opts SubscribeLogsOptions, onEvent func(PipelineLogEvent) error) error {\n\tvar repo []string\n\tif opts.Repo != \"\" {\n\t\trepo = []string{opts.Repo}\n\t}\n\tstreamURL, err := c.subscribeLogsURL(pipelineID, opts.Workflows, repo)\n\tif err != nil {\n\t\treturn err\n\t}\n\tdelays := opts.RetryDelays"
    }
  ],
  "missing": [
    "Exact isFullCommitSHA implementation and accepted SHA format are not shown.",
    "Exact legacy TriggerPipeline wire response schema before the pipelines-array form is not shown; only the compatibility shim is shown.",
    "Full resolvePipelineRevision behavior after the shown local-resolution branch is not shown.",
    "Detailed semantics of fields such as Stream beyond their names are not specified in the provided spans."
  ]
}
````

## trace-base

Status: completed. Evidence bytes: 16186. Tokens: 15080. Seconds: 49.993. Scoring: 0/6 exact cited checks; 3 valid / 8 invalid citations.

````text
{
  "answer": "Static trigger path visible in the provided spans: `newPipelineTriggerCommand` builds the Cobra command; its RunE calls `resolveTargetFlag`, then `service.TriggerPipeline(ctx, target, revision, workflows)`, and on success calls `output(..., renderPipelineTrigger)`. `app.Service.TriggerPipeline` resolves the revision with `s.resolvePipelineRevision` (full commit SHA returns `commit, \"\"`; other revisions are resolved locally), obtains a spindle client with `s.spindle.NewWithToken(spindleHost, token)`, and calls `client.TriggerPipeline(ctx, spindle.TriggerPipelineInput{Repo: repoDID, Event: spindle.ManualTrigger{LexiconTypeID: \"org.tangled.ci.trigger.manual\", Repo: repoDID, SHA: commit, Ref: ref, Workflows: workflows}})`. The spindle response is converted to `app.PipelineTriggerResult` by copying `response.Pipelines` and `response.Message`, plus `Commit` and `Workflows`; if at least one pipeline exists, the legacy single `Pipeline` field is set to `response.Pipelines[0]`. The CLI consumer is `output`/`renderPipelineTrigger`. Logs are a separate path: the CLI logs command uses the `pipelineLogsService.PipelineLogs` shape; `app.Service.PipelineLogs` fetches the owned pipeline, builds `spindle.SubscribeLogsOptions{Repo, Workflows, Live}`, calls `client.SubscribePipelineLogsWithOptions`, and converts each `spindle.PipelineLogEvent` to `app.PipelineLogEvent`; the spindle client streams over WebSocket and may retry. Exact current envelope: `TriggerPipelineOutput` has `pipelines []string` and `message string`; app/MCP add legacy `pipeline string`. Exact legacy envelope: the single `pipeline` string field. Unresolved: command registration, `spindleHost`/`repoDID`/token resolution lines, concrete `spindle.Client.TriggerPipeline` implementation and endpoint literal, `ManualTrigger` full definition, and logs WebSocket URL/auth/retry defaults.",
  "citations": [
    {
      "path": "internal/cli/pipeline_trigger.go",
      "start": 8,
      "end": 23,
      "quote": "\t\"github.com/alyraffauf/tg/internal/app\"\n)\n\nfunc newPipelineTriggerCommand(service *app.Service) *cobra.Command {\n\tvar repository string\n\tvar workflows []string\n\n\tcommand := &cobra.Command{\n\t\tUse:   \"trigger <revision>\",\n\t\tShort: \"Trigger pipelines for a Git revision\",\n\t\tLong: `Trigger pipelines for a commit or branch.\n\nA full commit SHA works outside a Git checkout. tg resolves other revisions in\nthe current checkout. Without --repo, tg uses the origin remote.`,\n\t\tArgs: cobra.ExactArgs(1),"
    },
    {
      "path": "internal/cli/pipeline_trigger.go",
      "start": 25,
      "end": 47,
      "quote": "\t\t\ttarget, err := resolveTargetFlag(cmd.Context(), repository, service)\n\t\t\tif err != nil {\n\t\t\t\treturn err\n\t\t\t}\n\t\t\tresult, err := service.TriggerPipeline(cmd.Context(), target, args[0], workflows)\n\t\t\tif err != nil {\n\t\t\t\treturn err\n\t\t\t}\n\t\t\treturn output(cmd, result, func(result *app.PipelineTriggerResult) {\n\t\t\t\trenderPipelineTrigger(cmd.OutOrStdout(), result)\n\t\t\t})\n\t\t},\n\t}\n\tcommand.Flags().StringVarP(&repository, \"repo\", \"R\", \"\", \"Target repository as handle/repo\")\n\tcommand.Flags().StringSliceVarP(&workflows, \"workflow\", \"w\", nil, \"Workflow to trigger (repeatable)\")\n\treturn command"
    },
    {
      "path": "internal/app/pipeline_trigger.go",
      "start": 7,
      "end": 15,
      "quote": "\t\"github.com/alyraffauf/tg/spindle\"\n)\n\n// TriggerPipeline starts a manual pipeline for revision. A full commit SHA can be\n// used without a local Git checkout; other revisions are resolved locally.\nfunc (s *Service) TriggerPipeline(ctx context.Context, target Target, revision string, workflows []string) (*PipelineTriggerResult, error) {\n\tcommit, ref, err := s.resolvePipelineRevision(ctx, revision)\n\tif err != nil {"
    },
    {
      "path": "internal/app/pipeline_trigger.go",
      "start": 29,
      "end": 53,
      "quote": "\t}\n\tclient, err := s.spindle.NewWithToken(spindleHost, token)\n\tif err != nil {\n\t\treturn nil, fmt.Errorf(\"connect to pipeline spindle: %w\", err)\n\t}\n\tresponse, err := client.TriggerPipeline(ctx, spindle.TriggerPipelineInput{\n\t\tRepo:  repoDID,\n\t\tEvent: spindle.ManualTrigger{LexiconTypeID: \"org.tangled.ci.trigger.manual\", Repo: repoDID, SHA: commit, Ref: ref, Workflows: workflows},\n\t})\n\tif err != nil {\n\t\treturn nil, err\n\t}\n\tresult := &PipelineTriggerResult{Pipelines: response.Pipelines, Message: response.Message, Commit: commit, Workflows: workflows}\n\tif len(response.Pipelines) > 0 {\n\t\t// Preserve the existing JSON field for callers expecting a single pipeline.\n\t\tresult.Pipeline = response.Pipelines[0]\n\t}\n\treturn result, nil"
    },
    {
      "path": "spindle/ci_types.go",
      "start": 90,
      "end": 104,
      "quote": "\tCursor    string     `json:\"cursor,omitempty\"`\n\tTotal     int        `json:\"total\"`\n}\n\ntype CancelPipelineInput struct {\n\tPipeline  string   `json:\"pipeline\"`\n\tRepo      string   `json:\"repo\"`\n\tWorkflows []string `json:\"workflows,omitempty\"`\n}\n\ntype TriggerPipelineInput struct {\n\tRepo  string        `json:\"repo\"`\n\tEvent ManualTrigger `json:\"event\"`\n}"
    },
    {
      "path": "spindle/ci_types.go",
      "start": 123,
      "end": 132,
      "quote": "\n\ntype RetryPipelineOutput struct {\n\tPipeline string `json:\"pipeline\"`\n}\n\ntype TriggerPipelineOutput struct {\n\tPipelines []string `json:\"pipelines\"`\n\tMessage   string   `json:\"message,omitempty\"`\n}"
    },
    {
      "path": "mcp/src/tgmcp/models.py",
      "start": 432,
      "end": 440,
      "quote": "class PipelineTriggerResult(TGOutput):\n    pipeline: str\n    pipelines: list[str] = Field(default_factory=list)\n    message: str = \"\"\n    commit: str\n    workflows: list[str] = Field(default_factory=list)"
    },
    {
      "path": "internal/cli/pipeline_logs.go",
      "start": 14,
      "end": 23,
      "quote": "\t\"github.com/alyraffauf/tg/internal/app\"\n)\n\ntype pipelineLogsService interface {\n\tTargetFromCWD(context.Context) (app.Target, error)\n\tPipelineStatus(context.Context, app.Target) (*app.PipelineStatusResult, error)\n\tPipelineLogs(context.Context, app.Target, string, []string, func(app.PipelineLogEvent) error) error\n}"
    },
    {
      "path": "internal/cli/pipeline_logs.go",
      "start": 31,
      "end": 39,
      "quote": "\tvar workflows []string\n\n\tcommand := &cobra.Command{\n\t\tUse:   \"logs [id]\",\n\t\tShort: \"Stream pipeline logs\",\n\t\tLong: `Stream logs from a pipeline.\n\nWithout an ID, tg uses the latest pipeline. Without --repo, tg uses the origin\nremote in the current directory. Use --workflow to select workflows.`,"
    },
    {
      "path": "internal/app/pipeline_logs.go",
      "start": 24,
      "end": 32,
      "quote": "\tpipeline, err := fetchOwnedPipeline(ctx, client, target, repoDID, pipelineID)\n\tif err != nil {\n\t\treturn err\n\t}\n\topts := spindle.SubscribeLogsOptions{\n\t\tRepo:      repoDID,\n\t\tWorkflows: workflows,\n\t\tLive:      pipelineHasUnfinishedWorkflow(pipeline.Workflows),\n\t}"
    },
    {
      "path": "spindle/ci_subscribe_pipeline_logs.go",
      "start": 42,
      "end": 58,
      "quote": "\t\tWorkflows: workflows,\n\t}, onEvent)\n}\n\n// SubscribePipelineLogsWithOptions streams log events from a pipeline over\n// WebSocket. When opts.Live is true, unexpected connection drops are retried\n// with backoff while skipping already-emitted events per workflow.\nfunc (c *Client) SubscribePipelineLogsWithOptions(ctx context.Context, pipelineID string, opts SubscribeLogsOptions, onEvent func(PipelineLogEvent) error) error {\n\tvar repo []string\n\tif opts.Repo != \"\" {\n\t\trepo = []string{opts.Repo}\n\t}\n\tstreamURL, err := c.subscribeLogsURL(pipelineID, opts.Workflows, repo)\n\tif err != nil {\n\t\treturn err\n\t}\n\tdelays := opts.RetryDelays"
    }
  ],
  "missing": [
    "Exact registration or callers of `newPipelineTriggerCommand` and the logs command constructor are not present in the provided spans.",
    "internal/app/pipeline_trigger.go lines 16-28 are omitted, so `repoDID`, `spindleHost`, and token resolution are unresolved.",
    "The concrete `spindle.Client.TriggerPipeline` implementation, HTTP/XRPC method, endpoint literal, authentication, and decoding are unavailable because spindle/ci_trigger_pipeline.go is an omitted candidate.",
    "The full `ManualTrigger` struct definition is not shown; only its populated fields are visible.",
    "Concrete implementations of `resolveTargetFlag`, `output`, `renderPipelineTrigger`, `resolveRepo`, `fetchOwnedPipeline`, and `pipelineHasUnfinishedWorkflow` are not shown.",
    "The logs command's constructor name and its exact invocation of `service.PipelineLogs` are omitted from the provided spans.",
    "WebSocket URL construction via `subscribeLogsURL`, auth query parameters, retry defaults, and part of event conversion are unresolved or omitted."
  ]
}
````

## trace-trace

Status: completed. Evidence bytes: 16308. Tokens: 12720. Seconds: 33.043. Scoring: 1/6 exact cited checks; 6 valid / 4 invalid citations.

````text
{
  "answer": "Static path: `newPipelineTriggerCommand` builds the `trigger <revision>` Cobra command. Its `RunE` calls `resolveTargetFlag`, then `service.TriggerPipeline(ctx, target, args[0], workflows)`. `(*app.Service).TriggerPipeline` resolves the revision into `commit` and `ref`, resolves spindle host/repo DID, obtains an authenticated PDS and token, creates a spindle client, and calls `client.TriggerPipeline` with `spindle.TriggerPipelineInput{Repo: repoDID, Event: spindle.ManualTrigger{... commit/ref/workflows ...}}`. The spindle response is converted to `app.PipelineTriggerResult` with `Pipelines`, `Message`, `Commit`, and `Workflows`; when pipelines exist, `Pipeline` is also set to `response.Pipelines[0]` as a legacy single-pipeline field. The CLI consumer is `output`, which delegates to `outputWithMarkdown`; with no markdown callback it calls the human renderer `renderPipelineTrigger`, or JSON/Markdown rendering depending on flags. The supplied path does not show pipeline log streaming; only scheduled pipeline IDs and a message are returned. All listed call edges are static syntax candidates, not proven runtime calls. Unresolved receivers/helpers include `cmd.Context`, `cmd.OutOrStdout`, `service.TargetFromCWD`, `s.resolvePipelineRevision`, `s.pipelineTarget`, `s.authenticatedPDS`, `s.spindleToken`, `client.TriggerPipeline`, and the spindle HTTP endpoint. The exact request envelope is `TriggerPipelineInput` JSON `{\"repo\",\"event\"}` and `ManualTrigger` JSON `{\"$type\",\"commit\",\"repo\",\"ref,omitempty\",\"workflows,omitempty\"}`. The app result envelope is `{\"pipeline\",\"pipelines,omitempty\",\"message,omitempty\",\"commit\",\"workflows,omitempty\"}`.",
  "citations": [
    {
      "path": "internal/cli/pipeline_trigger.go",
      "start": 12,
      "end": 31,
      "quote": "func newPipelineTriggerCommand(service *app.Service) *cobra.Command {\n\tvar repository string\n\tvar workflows []string\n\n\tcommand := &cobra.Command{\n\t\tUse:   \"trigger <revision>\",\n\t\tShort: \"Trigger pipelines for a Git revision\",\n\t\tLong: `Trigger pipelines for a commit or branch.\n\nA full commit SHA works outside a Git checkout. tg resolves other revisions in\nthe current checkout. Without --repo, tg uses the origin remote.`,\n\t\tArgs: cobra.ExactArgs(1),\n\t\tRunE: func(cmd *cobra.Command, args []string) error {\n\t\t\ttarget, err := resolveTargetFlag(cmd.Context(), repository, service)\n\t\t\tif err != nil {\n\t\t\t\treturn err\n\t\t\t}\n\t\t\tresult, err := service.TriggerPipeline(cmd.Context(), target, args[0], workflows)"
    },
    {
      "path": "internal/cli/pipeline_trigger.go",
      "start": 32,
      "end": 53,
      "quote": "\t\t\tif err != nil {\n\t\t\t\treturn err\n\t\t\t}\n\t\t\treturn output(cmd, result, func(result *app.PipelineTriggerResult) {\n\t\t\t\trenderPipelineTrigger(cmd.OutOrStdout(), result)\n\t\t\t})\n\t\t},\n\t}\n\tcommand.Flags().StringVarP(&repository, \"repo\", \"R\", \"\", \"Target repository as handle/repo\")\n\tcommand.Flags().StringSliceVarP(&workflows, \"workflow\", \"w\", nil, \"Workflow to trigger (repeatable)\")\n\treturn command\n}\n\nfunc renderPipelineTrigger(writer io.Writer, result *app.PipelineTriggerResult) {\n\tif len(result.Pipelines) == 0 {\n\t\t_, _ = fmt.Fprintln(writer, \"No pipelines were scheduled.\")\n\t}\n\tfor _, pipeline := range result.Pipelines {\n\t\t_, _ = fmt.Fprintf(writer, \"Triggered pipeline %s.\\n\", pipeline)\n\t}\n\tif result.Message != \"\" {\n\t\t_, _ = fmt.Fprintln(writer, result.Message)\n\t}\n}"
    },
    {
      "path": "internal/app/pipeline_trigger.go",
      "start": 11,
      "end": 47,
      "quote": "// TriggerPipeline starts a manual pipeline for revision. A full commit SHA can be\n// used without a local Git checkout; other revisions are resolved locally.\nfunc (s *Service) TriggerPipeline(ctx context.Context, target Target, revision string, workflows []string) (*PipelineTriggerResult, error) {\n\tcommit, ref, err := s.resolvePipelineRevision(ctx, revision)\n\tif err != nil {\n\t\treturn nil, err\n\t}\n\tspindleHost, repoDID, err := s.pipelineTarget(ctx, target)\n\tif err != nil {\n\t\treturn nil, err\n\t}\n\tpds, _, err := s.authenticatedPDS(ctx)\n\tif err != nil {\n\t\treturn nil, err\n\t}\n\ttoken, err := s.spindleToken(ctx, target, pds, spindleHost, repoDID, \"org.tangled.event.notifyEvent\")\n\tif err != nil {\n\t\treturn nil, err\n\t}\n\tclient, err := s.spindle.NewWithToken(spindleHost, token)\n\tif err != nil {\n\t\treturn nil, fmt.Errorf(\"connect to pipeline spindle: %w\", err)\n\t}\n\tresponse, err := client.TriggerPipeline(ctx, spindle.TriggerPipelineInput{\n\t\tRepo:  repoDID,\n\t\tEvent: spindle.ManualTrigger{LexiconTypeID: \"org.tangled.ci.trigger.manual\", Repo: repoDID, SHA: commit, Ref: ref, Workflows: workflows},\n\t})\n\tif err != nil {\n\t\treturn nil, err\n\t}\n\tresult := &PipelineTriggerResult{Pipelines: response.Pipelines, Message: response.Message, Commit: commit, Workflows: workflows}\n\tif len(response.Pipelines) > 0 {\n\t\t// Preserve the existing JSON field for callers expecting a single pipeline.\n\t\tresult.Pipeline = response.Pipelines[0]\n\t}\n\treturn result, nil\n}"
    },
    {
      "path": "spindle/ci_types.go",
      "start": 100,
      "end": 111,
      "quote": "type TriggerPipelineInput struct {\n\tRepo  string        `json:\"repo\"`\n\tEvent ManualTrigger `json:\"event\"`\n}\n\ntype ManualTrigger struct {\n\tLexiconTypeID string   `json:\"$type\"`\n\tSHA           string   `json:\"commit\"`\n\tRepo          string   `json:\"repo\"`\n\tRef           string   `json:\"ref,omitempty\"`\n\tWorkflows     []string `json:\"workflows,omitempty\"`\n}"
    },
    {
      "path": "internal/app/domain_types.go",
      "start": 189,
      "end": 196,
      "quote": "// PipelineTriggerResult describes the pipelines scheduled by a manual trigger.\ntype PipelineTriggerResult struct {\n\tPipeline  string   `json:\"pipeline\"`\n\tPipelines []string `json:\"pipelines,omitempty\"`\n\tMessage   string   `json:\"message,omitempty\"`\n\tCommit    string   `json:\"commit\"`\n\tWorkflows []string `json:\"workflows,omitempty\"`\n}"
    },
    {
      "path": "internal/cli/target.go",
      "start": 34,
      "end": 41,
      "quote": "// resolveTargetFlag returns the target from a --repo flag value, or by\n// detecting the git remote in the CWD when the flag is unset.\nfunc resolveTargetFlag(ctx context.Context, repoFlag string, service cwdTargetResolver) (app.Target, error) {\n\tif repoFlag != \"\" {\n\t\treturn app.ParseTarget(repoFlag)\n\t}\n\treturn service.TargetFromCWD(ctx)\n}"
    },
    {
      "path": "internal/app/target.go",
      "start": 18,
      "end": 25,
      "quote": "// Target identifies a repository by owner handle (or DID) and repo name.\ntype Target struct {\n\tHandle  string\n\tRepo    string\n\tRepoDID string\n\t// ownerDID preserves the verified owner when a repository DID was resolved.\n\townerDID string\n}"
    },
    {
      "path": "internal/app/target.go",
      "start": 34,
      "end": 48,
      "quote": "// ParseTarget parses a \"handle/repo\", \"did:plc:.../repo\", or bare repository\n// DID (\"did:plc:...\") argument.\nfunc ParseTarget(arg string) (Target, error) {\n\tif !strings.Contains(arg, \"/\") {\n\t\tif did, err := syntax.ParseDID(arg); err == nil {\n\t\t\treturn Target{RepoDID: did.String()}, nil\n\t\t}\n\t\treturn Target{}, fmt.Errorf(\"expected handle/repo or repository DID, got %q\", arg)\n\t}\n\tparts := strings.SplitN(arg, \"/\", 2)\n\tif len(parts) != 2 || parts[0] == \"\" || parts[1] == \"\" || strings.Contains(parts[1], \"/\") {\n\t\treturn Target{}, fmt.Errorf(\"expected handle/repo or repository DID, got %q\", arg)\n\t}\n\treturn Target{Handle: parts[0], Repo: parts[1]}, nil\n}"
    },
    {
      "path": "internal/cli/output.go",
      "start": 48,
      "end": 54,
      "quote": "// output dispatches structured data to JSON (when --json is set), raw Markdown\n// (when --markdown is set), or a human-readable renderer.\n//\n//nolint:forbidigo // generic output boundary forwards domain values to JSON/Markdown/human renderers\nfunc output[T any](cmd *cobra.Command, data T, human func(T)) error {\n\treturn outputWithMarkdown(cmd, data, nil, human)\n}"
    },
    {
      "path": "internal/cli/markdown.go",
      "start": 16,
      "end": 41,
      "quote": "// outputWithMarkdown dispatches JSON, raw Markdown, or human output. Use it\n// when Markdown needs command-specific context beyond data itself.\n//\n//nolint:forbidigo // generic type assertion checks optional MutationWarnings interface\nfunc outputWithMarkdown[T any](cmd *cobra.Command, data T, markdown func(io.Writer, T) error, human func(T)) error {\n\tjsonOutput, _ := cmd.Flags().GetBool(\"json\")\n\tmarkdownOutput, _ := cmd.Flags().GetBool(\"markdown\")\n\tif jsonOutput && markdownOutput {\n\t\treturn errConflictingOutputFormats\n\t}\n\tif jsonOutput {\n\t\treturn renderJSON(cmd.OutOrStdout(), data)\n\t}\n\t//nolint:forbidigo // generic type assertion checks optional MutationWarnings interface\n\tif result, ok := any(data).(interface{ MutationWarnings() []string }); ok {\n\t\trenderWarnings(cmd.ErrOrStderr(), result.MutationWarnings())\n\t}\n\tif markdownOutput {\n\t\tif markdown != nil {\n\t\t\treturn markdown(cmd.OutOrStdout(), data)\n\t\t}\n\t\treturn renderMarkdownValue(cmd.OutOrStdout(), data)\n\t}\n\thuman(data)\n\treturn nil\n}"
    }
  ],
  "missing": [
    "Implementation of app.Service.resolvePipelineRevision, pipelineTarget, authenticatedPDS, and spindleToken",
    "spindle client TriggerPipeline implementation and its HTTP endpoint/method/literal",
    "Definition of the spindle response type and its Pipelines/Message fields",
    "Any pipeline log streaming command, request type, response fields, or consumer",
    "Cobra command/receiver definitions for cmd.Context and cmd.OutOrStdout",
    "Runtime proof for any edge; supplied edges are static syntax candidates only"
  ]
}
````

## view-contiguous

Status: completed. Evidence bytes: 2827. Tokens: 2829. Seconds: 9.62. Scoring: exact text: True; exact range: True.

````text
{"declaration":"// PipelineLogData is one line of workflow output.\ntype PipelineLogData struct {\n\tStep     int64  `json:\"step\"`\n\tTime     string `json:\"time\"`\n\tStream   string `json:\"stream\"`\n\tContent  string `json:\"content\"`\n\tWorkflow string `json:\"workflow\"`\n}","start":145,"end":152,"feedback":"The initial span was partial; the expanded contiguous lines 145-152 provide the complete declaration."}
````

## view-delta

Status: completed. Evidence bytes: 2635. Tokens: 2533. Seconds: 6.221. Scoring: exact text: True; exact range: True.

````text
{"declaration":"// PipelineLogData is one line of workflow output.\ntype PipelineLogData struct {\n\tStep     int64  `json:\"step\"`\n\tTime     string `json:\"time\"`\n\tStream   string `json:\"stream\"`\n\tContent  string `json:\"content\"`\n\tWorkflow string `json:\"workflow\"`\n}","start":145,"end":152,"feedback":"The parent span ended after Stream; the expansion supplied Content, Workflow, and the closing brace to complete the declaration."}
````
