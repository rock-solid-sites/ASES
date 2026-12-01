#!/usr/bin/env bash
set -euo pipefail
export B2_CACHE_ENABLED=false
request="$(printf 'codegraph-v1\n'; cat .github/scripts/codegraph-peritus-qualification-request.json)"
bash .github/scripts/codegraph-public-explore.sh Corvidae-Coding-Projects/Project-Peritus "$request" 9af00845b71a4ee793ecc2f9b5d05adb749a009d
python3 - "$CODEGRAPH_RESULT_DIR" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
receipts=json.loads((p/'receipts.json').read_text())
assert len(receipts)==20 and all(r['status']=='ok' for r in receipts), receipts
expected=[
('ProductRunService','crates/app/peritus-daemon/src/product_run.rs',58),
('ProductRunner','crates/app/peritus-product-runner/src/execution/types.rs',21),
('DeveloperLoop','crates/orchestration/peritus-agent/src/developer/entry.rs',12),
('AgentDriver','crates/orchestration/peritus-agent/src/runtime/driver.rs',235),
('OrchestratorDriver','crates/orchestration/peritus-orchestrator/src/runtime/driver.rs',37)]
for i,(symbol,path,line) in enumerate(expected,3):
    nodes=json.loads((p/f'{i:02d}-query.json').read_text())
    assert any(x['node']['name']==symbol and x['node']['filePath']==path and x['node']['startLine']==line for x in nodes), symbol
launch=(p/'08-node.txt').read_text()
assert all(x in launch for x in ['ProductRunner::converse_folder','ProductRunner::converse','ProductRunner::run_folder','ProductRunner::run(']), launch
driver=(p/'09-node.txt').read_text()
assert all(x in driver for x in ['DeveloperLoop::run_interactive_for_role','DeveloperLoop::run_with_context','DeveloperLoop::run(']), driver
callers=json.loads((p/'10-callers.json').read_text())
assert not callers['ambiguous'] and not callers['truncated']
assert any(x['name']=='spawn' and x['filePath']=='crates/app/peritus-daemon/src/product_run/execution/launch.rs'
           and 127 in x['lines'] and 'calls' in x['relationships'] for x in callers['callers']), callers
callees=json.loads((p/'11-callees.json').read_text())
assert not callees['ambiguous'] and not callees['truncated']
for name,file,line in [('converse_folder','folder.rs',107),('converse','conversation.rs',116),
                       ('run_folder','folder.rs',119),('run','driver.rs',127)]:
    assert any(x['name']==name and x['filePath']=='crates/app/peritus-product-runner/src/execution/'+file
               and line in x['lines'] and 'calls' in x['relationships'] for x in callees['callees']), name
providers=json.loads((p/'13-query.json').read_text())
assert any(x['node']['name']=='ModelProvider' and x['node']['filePath']=='crates/model/peritus-provider-core/src/adapter.rs' and x['node']['startLine']==27 for x in providers),providers
impl=json.loads((p/'14-implementations.json').read_text())
assert not impl['ambiguous'] and not impl['filteredOut']
expected_impls={
 'AnthropicClient':'crates/model/peritus-provider-anthropic/src/client.rs',
 'ChatGptProvider':'crates/model/peritus-provider-openai/src/chatgpt/provider.rs',
 'ClaudeRuntimeProvider':'crates/model/peritus-provider-anthropic/src/runtime/provider.rs',
 'CodexRuntimeProvider':'crates/model/peritus-provider-openai/src/runtime/provider.rs',
 'CompatibleClient':'crates/model/peritus-provider-compatible/src/client.rs',
 'EffortSelection':'crates/model/peritus-provider-core/src/effort.rs',
 'GoogleClient':'crates/model/peritus-provider-google/src/client.rs',
 'HostedProvider':'crates/app/peritus-daemon/src/component/hosted.rs',
 'OpenAiProvider':'crates/model/peritus-provider-openai/src/client.rs',
 'OpenCodeRuntimeProvider':'crates/model/peritus-provider-opencode/src/provider.rs',
}
actual={(x['name'],x['filePath']) for d in impl['definitions'] for x in d['implementations'] if x['relation']=='implements'}
assert set(expected_impls.items()) <= actual, set(expected_impls.items())-actual

files=json.loads((p/'15-files.json').read_text())
assert 'peritus-provider-core/src/adapter.rs' in json.dumps(files)
status=json.loads((p/'index-status.json').read_text())
assert status['index']['state']=='complete' and not status['index']['reindexRecommended']
print('PASS: Peritus five definitions, exact source call sites, four method call edges, provider trait and ten actual implementations, all twelve native operations and index status')
print('Inspect caller/callee/implementation results against source before claiming research readiness.')
PY
