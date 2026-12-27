"""TESS pixels: 13x13 cut-outs around a star for one sector, only the frames near the dip and beside it"""
import sys,os,io,zipfile,requests,json,time
P=json.load(open('plan.json'));U={u['tic']:u for k in 'FNE' for u in P[k]}
def one(a):
    t,s=a.split(':');f=f'cut/{t}_{int(s):04d}.fits'
    if os.path.exists(f): return a,'have'
    u=U[t]
    for k in range(3):
        try:
            r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=u['ra'],dec=u['dec'],y=13,x=13,units='px',sector=s),timeout=280)
            if r.ok and r.content[:2]==b'PK':
                z=zipfile.ZipFile(io.BytesIO(r.content));n=[x for x in z.namelist() if x.endswith('.fits')];open(f,'wb').write(z.read(n[0]));return a,len(n),os.path.getsize(f)
            e=f'{r.status_code} {r.text[:100]}'
        except Exception as x: e=str(x)[:90]
        time.sleep(6)
    return a,'FAILED '+e
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex:
    for x in ex.map(one,sys.argv[1:]): print(*x,flush=True)
