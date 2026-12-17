"""Run exact pinned Python engine on prepared fixture datasets (no packaged data or network)."""
import json,sys
from pathlib import Path
from wappalyzer_pure.engine import Wappalyzer
inp=json.loads(Path(sys.argv[1]).read_bytes())
out={}
for name,d in inp["datasets"].items():
 engine=Wappalyzer({"Fixture":d},{})
 out[name]={o["id"]:sorted(engine.fingerprint(o["headers"],o["body"].encode())) for o in inp["observations"]}
Path(sys.argv[2]).write_text(json.dumps(out,sort_keys=True))
print("Python native detector",len(out),"datasets",len(inp["observations"]),"observations")
