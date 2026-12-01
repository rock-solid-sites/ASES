#!/usr/bin/env python3
"""Narrow release-authority regression guard, not a general static analyzer."""
import re
from pathlib import Path
root=Path(".github")
consumers={
    "scripts/codegraph-public-explore.sh": ("codegraph-release.json", ".version", ".extraction"),
    "scripts/install-codegraph-release.sh": ("codegraph-release.json", ".version", ".sha256", ".signer_workflow"),
    "scripts/codegraph-cache-candidates.py": ("codegraph-release.json", "current_cli = approved_cli()"),
    "scripts/test-codegraph-b2-cache.sh": ("install-codegraph-release.sh",),
    "scripts/codegraph-release-check.cjs": ("codegraph-release.json",),
    "workflows/codegraph-public-explore.yml": ("install-codegraph-release.sh", "codegraph-release-check.cjs"),
}
for path, needles in consumers.items():
    text=(root/path).read_text()
    for needle in needles:
        assert needle in text, f"{path}: missing authority dependency {needle}"
    if path.endswith(".py"):
        text=text.split("class Tests",1)[0] if "class Tests" in text else text
        # The classifier has explicit historical-version fixtures; check actual entry point and old literal parser.
        assert 'Path(".github/scripts/codegraph-public-explore.sh").read_text()' not in text, path
    else:
        assert not re.search(r'@colbymchenry/codegraph@\d+\.\d+\.\d+|(?:cli_version|VER|CODEGRAPH_VERSION)\s*=\s*["\x27]\d+\.\d+\.\d+["\x27]',text),f"{path}: independent release pin"
print("PASS: named operational consumers reference canonical release authority; no known independent installer/version literal")
