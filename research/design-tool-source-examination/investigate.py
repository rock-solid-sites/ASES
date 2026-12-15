import os,sys,json,pathlib,subprocess,hashlib,shutil,time
from discover import source
from fusion import encode,verify
from fusion_v3 import fused,render
P=pathlib.Path
repo,rev,worker,out=sys.argv[1:];out=P(out).resolve();out.mkdir()
cases=[
 "How does an agent discover and select existing approved design system components, and what actual runtime gate or validation prevents creating or using an unauthorized component? Identify write path, decision record, failure and bypass conditions.",
 "How does an agent construct or edit a screen using existing HTML CSS JavaScript or library components? Trace import, document representation, renderer, component binding, editing tools, persistence and export; distinguish actual reusable source from generated approximations."
]
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inv,files,bytes_read=source(repo,rev,out/'source.git')
dump(out/'inventory.json',inv);dump(out/'source-store.json',{'repository':repo,'revision':rev,'files':files})
shutil.rmtree(out/'source.git')
ops=[{'op':'status'}]+[{'op':'explore','question':q,'max_files':8} for q in cases]
baseline=out/'baseline';archive=out/'graph.tar.gz'
e=dict(os.environ,B2_CACHE_ENABLED='false',CODEGRAPH_RESULT_DIR=str(baseline),CODEGRAPH_PORTABLE_MODE='export',CODEGRAPH_PORTABLE_ARCHIVE=str(archive))
r=subprocess.run(['bash',str(P(worker)/'.github/scripts/codegraph-public-explore.sh'),repo,'codegraph-v1\n'+json.dumps({'requests':ops}),rev],env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=600)
(out/'worker.log').write_bytes(r.stdout)
assert r.returncode==0, 'native worker failed (no silent rebuild)'
receipts=json.loads((baseline/'receipts.json').read_text())
ex=[x for x in receipts if x['op']=='explore'];assert len(ex)==len(cases)
receipt=json.loads((baseline/'portable-archive-receipt.json').read_text())
assert sha(archive)==receipt['sha256']
summary={'repository':repo,'revision':rev,'eligible_files':len(files),'bytes_read':bytes_read,'source_store_sha256':sha(out/'source-store.json'),'inventory_sha256':sha(out/'inventory.json'),'graph_sha256':sha(archive),'questions':[]}
for i,(q,op) in enumerate(zip(cases,ex),1):
 dest=out/f'q{i}';dest.mkdir()
 explore=(baseline/op['stdout']).read_text()
 packet,audit=fused(files,q,repo,rev,explore,16384)
 verify(packet,files)
 (dest/'packet.json').write_bytes(encode(packet));(dest/'prompt.txt').write_text(render(packet))
 dump(dest/'audit.json',audit)
 summary['questions'].append({'question':q,'packet_bytes':(dest/'packet.json').stat().st_size,'packet_sha256':sha(dest/'packet.json'),'graph_stdout':op['stdout'],'audit':audit})
dump(out/'summary.json',summary);print(json.dumps(summary))
