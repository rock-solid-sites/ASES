"""Read-only native launcher catalogue evidence; not route authorization."""
import subprocess

PREFIXES = {'cloudflare':'cloudflare-workers-ai', 'deepseek':'deepseek', 'vercel':'vercel'}

def opencode_catalogue(run=subprocess.run):
    result = run(['/usr/local/bin/opencode','models','--standalone'],
                 capture_output=True,text=True,timeout=25,check=True)
    lines = [line.strip() for line in result.stdout.splitlines()]
    return {line for line in lines if '/' in line and not line.startswith('#')}

def annotate(provider, models, catalogue):
    prefix = PREFIXES.get(provider)
    output=[]
    for model in models:
        entry=dict(model)
        native_id=prefix+'/'+model['id'] if prefix else None
        entry['launchers'] = ([{'launcher':'opencode','model_id':native_id,
                               'evidence':'native_launcher_catalogue',
                               'invocation_qualified':False}]
                              if native_id in catalogue else [])
        output.append(entry)
    return output
