from k280_data import *
from pathlib import Path
for name in ['sort80','ceiling_result','targets']:
    resp=requests.get(f'https://raw.githubusercontent.com/derek/transit-trials/main/searches/TTS-0074/data/{name}.csv',timeout=40)
    if resp.ok:
        (root/('tts74_'+name+'.csv')).write_bytes(resp.content)
        print(resp.text.splitlines()[0],[(j,s) for j,s in enumerate(resp.text.splitlines(),1) if '280321964' in s][:1],flush=True)
r=requests.get('https://api.github.com/repos/derek/transit-trials/contents/searches/TTS-0074',timeout=30)
print(r.status_code)
r.raise_for_status()
(root/'tts74.json').write_bytes(r.content)
for ent in r.json():
    print(ent['name'],ent['size'],flush=True)
    if ent['name'].endswith(('.csv','.md','.tsv','.json')) and ent['size']<12000000 and ent['download_url']:
        resp=requests.get(ent['download_url'],timeout=45)
        if resp.ok:
            (root/('tts74_'+Path(ent['name']).name)).write_bytes(resp.content)
            print([s[:270] for s in resp.text.splitlines() if '280321964' in s][:3])
