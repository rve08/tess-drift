import requests, re, time, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
out = Path('teams/deepseek2/cache/who_is_right/kepler')
out.mkdir(parents=True, exist_ok=True)
kics=[4244929,9657096,4078157,8122124,7506164,8563964,8143170]
jobs=[]
for k in kics:
    kp=f'{k:09d}'
    url=f'https://archive.stsci.edu/pub/kepler/lightcurves/{kp[:4]}/{kp}/'
    r=requests.get(url,timeout=60)
    files=[x for x in re.findall(r'href="([^"]+)"',r.text) if x.endswith('.fits')]
    for f in files: jobs.append((k,url+f))
print('files',len(jobs),flush=True)
def get(job):
    k,url=job
    d=out/f'kic_{k}'; d.mkdir(parents=True,exist_ok=True)
    p=d/url.rsplit('/',1)[1]
    if p.exists() and p.stat().st_size>10000: return k,p.name,p.stat().st_size,'skip'
    for attempt in range(4):
        try:
            r=requests.get(url,timeout=120)
            if r.status_code==200 and len(r.content)>10000:
                p.write_bytes(r.content); return k,p.name,len(r.content),'ok'
            print('bad',k,p.name,r.status_code,len(r.content),flush=True)
        except Exception as e: print('err',k,p.name,repr(e),flush=True)
        time.sleep(2+attempt*2)
    return k,p.name,0,'FAIL'
with ThreadPoolExecutor(max_workers=3) as ex:
    for res in ex.map(get,jobs):
        if res[3]!='skip': print(res,flush=True)
print('done',flush=True)
