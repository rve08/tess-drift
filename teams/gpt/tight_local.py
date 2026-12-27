from tight_get import *
import re
ids=dg.ticmatch(sorted(pick(),key=lambda r:r['source_id']),'tic329')
a=json.loads((D/'shared.json').read_text())
data={}
for r in pick():
 s=r['source_id'];tic=ids.get(s,'');files={}
 for name in sorted(a,reverse=True):
    if not tic or tic.zfill(16) not in name:continue
    k=int(re.search(r's(\d{4})-',name)[1]);files[k]=[tic,k,'qlp' if 'qlp' in name else 'spoc',name]
 data[s]=dict(tic=tic,items=list(files.values()))
(D/'local.json').write_text(json.dumps(data))
print(sum(bool(v['items']) for v in data.values()))
