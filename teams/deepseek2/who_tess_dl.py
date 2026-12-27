import requests, re, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
out=Path('teams/deepseek2/cache/who_is_right/tess'); out.mkdir(parents=True,exist_ok=True)
sectors={
 '229910746':[14,16,17,18,21,24,25,26,40,41,47,48,49,50,51,52,53,54,55,56,57,58,60,73,74,75,76,77,78,79,80,81,82,83,84,85,86],
 '243337122':[14,84,85],
 '356014478':[14,84,85],
 '230012179':[14,84,85],
 '259168350':[14,73,74,75,76,77,78,79,80,81,82,83,84,85],
}
jobs=[]
for tic,secs in sectors.items():
    tp=f'{int(tic):016d}'; path='/'.join([tp[:4],tp[4:8],tp[8:12],tp[12:]])
    for sec in secs:
        url=f'https://archive.stsci.edu/missions/tess/tid/s{sec:04d}/{path}/'
        ok=False
        for attempt in range(3):
            try:
                r=requests.get(url,timeout=60)
                if r.status_code==200:
                    files=[x for x in re.findall(r'href="([^"]+)"',r.text) if x.endswith('_lc.fits') and tic in x]
                    if files:
                        for f in files: jobs.append((tic,sec,url+f))
                        ok=True
                    print(tic,sec,r.status_code,'files',len(files),flush=True)
                    break
                else:
                    print(tic,sec,'status',r.status_code,flush=True)
            except Exception as e: print(tic,sec,'err',repr(e)[:80],flush=True)
            time.sleep(2)
        if not ok: print(tic,sec,'NO LC FOUND',flush=True)
print('total LC files',len(jobs),flush=True)
def get(job):
    tic,sec,url=job
    d=out/f'tic_{tic}'; d.mkdir(parents=True,exist_ok=True)
    p=d/url.rsplit('/',1)[1]
    if p.exists() and p.stat().st_size>10000: return tic,sec,p.name,p.stat().st_size,'skip'
    for attempt in range(4):
        try:
            r=requests.get(url,timeout=180)
            if r.status_code==200 and len(r.content)>10000:
                p.write_bytes(r.content); return tic,sec,p.name,len(r.content),'ok'
            print('bad',tic,sec,r.status_code,len(r.content),flush=True)
        except Exception as e: print('err',tic,sec,repr(e)[:80],flush=True)
        time.sleep(3)
    return tic,sec,p.name,0,'FAIL'
with ThreadPoolExecutor(max_workers=3) as ex:
    for res in ex.map(get,jobs):
        if res[4]!='skip': print(res,flush=True)
print('done',flush=True)
