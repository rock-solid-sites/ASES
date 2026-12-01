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
providers=json.loads((p/'13-query.json').read_text())
assert any(x['node']['name']=='ModelProvider' and 'peritus-provider-core' in x['node']['filePath'] for x in providers),providers
files=json.loads((p/'15-files.json').read_text())
assert 'peritus-provider-core/src/adapter.rs' in json.dumps(files)
status=json.loads((p/'index-status.json').read_text())
assert status['index']['state']=='complete' and not status['index']['reindexRecommended']
print('PASS: Peritus five definitions, two production call sites, provider trait and inventory, all twelve native operations, index status')
print('Inspect caller/callee/implementation results against source before claiming research readiness.')
PY
