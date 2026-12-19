"""Explicit, metered Groq rate-limit observation via one minimal inference request.
Never run on an automatic refresh-all; this request consumes model allowance.
"""
import json
import subprocess
from live_observation_v0 import observation

URL = 'https://api.groq.com/openai/v1/chat/completions'
MODEL = 'openai/gpt-oss-120b'
FIELDS = ('limit-requests','remaining-requests','limit-tokens','remaining-tokens','reset-requests','reset-tokens')

def observe(token):
    import tempfile, os
    payload=json.dumps({'model':MODEL,'messages':[{'role':'user','content':'Reply OK.'}],'max_completion_tokens':16})
    with tempfile.TemporaryDirectory(prefix='ases-groq-') as directory:
        path=os.path.join(directory,'request.json')
        with open(path,'w') as f:f.write(payload)
        os.chmod(path,0o600)
        config='url = "'+URL+'"\nheader = "Authorization: Bearer '+token+'"\nheader = "Content-Type: application/json"\nsilent\nshow-error\nmax-time = 20\n'
        p=subprocess.run(['curl','--config','-','--data-binary','@'+path,'--dump-header','/dev/stderr'],input=config,text=True,capture_output=True,timeout=25)
    status=None; fields={}
    for line in p.stderr.splitlines():
        if line.startswith('HTTP/'):
            try:status=int(line.split()[1]);fields={}
            except (IndexError,ValueError):pass
        if ':' in line:
            key,val=line.split(':',1)
            if key.lower().startswith('x-ratelimit-'):fields[key.lower()[12:]]=val.strip()
    data=None
    if p.returncode==0 and status==200:
        try:
            response=json.loads(p.stdout)
            values={k:fields[k] for k in FIELDS}
            for k in FIELDS[:4]:
                if not values[k].isdigit():raise ValueError('invalid limit')
                values[k]=int(values[k])
            if response.get('model') != MODEL or not isinstance(response.get('usage',{}).get('total_tokens'),int):raise ValueError('invalid response')
            data={'model':MODEL,'limits':values,'request_tokens':response['usage']['total_tokens']}
        except (KeyError,TypeError,ValueError):pass
    return [observation('groq','groq:credential-scoped','rate_limits',URL,status if p.returncode==0 else None,data)]
