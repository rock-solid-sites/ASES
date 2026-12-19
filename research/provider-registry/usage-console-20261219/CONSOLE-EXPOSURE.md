# Console exposure, 2026-12-19
Installed falsework-console now delegates `usage` to `/usr/local/bin/ases-resource-usage` and `models` to `/usr/local/bin/opencode models`, preserving native arguments and exit codes. Help advertises both. Verified live scoped DeepSeek, Mistral and Codex usage, and native OpenCode catalogue via `falsework-console models --standalone`. No inference used. Catalogue presence is not funding or reasoning qualification. Fresh independent chat discovery remains unverified. Existing desktop/source operations retained. Rollback copy on VPS. To reproduce, add these branches at the beginning of existing main():

```python
if len(sys.argv)>1 and sys.argv[1]=="usage":
    return subprocess.run(["/usr/local/bin/ases-resource-usage",*sys.argv[2:]]).returncode
if len(sys.argv)>1 and sys.argv[1]=="models":
    return subprocess.run(["/usr/local/bin/opencode","models",*sys.argv[2:]]).returncode
```
Update help description accordingly. Native Vibe Console work in separate active job; reconcile entry point before installation. No account identifiers or balances recorded here.
