import sys,os,io,csv,json,requests,time,numpy as np
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
m={int(k):v for k,v in json.load(open('data/sector_names.json')).items()}
C=json.load(open('nob/sectors.json'))
def g(a):
    T,k=a;f=f'nob/lc/{T}_2min_{k}.npz'
    if os.path.exists(f) or os.path.exists(f'nob/lc/{T}_spoc_{k}.npz') or k not in m:return 0
    u=f'mast:TESS/product/tess{m[k][0]}-s{k:04d}-{int(T):016d}-{m[k][1]}-s_lc.fits'
    for i in range(4):
        try:
            r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=90)
            if r.status_code==404:return 0
            if r.status_code==200 and r.content[:6]==b'SIMPLE':
                h=fits.open(io.BytesIO(r.content))[1].data;t=h['TIME'].astype(float);y=h['PDCSAP_FLUX'];q=(h['QUALITY']==0)&np.isfinite(t)&np.isfinite(y)
                if q.sum()<2000:return 0
                np.savez(f,t=t[q],f=y[q].astype(float));return 1
        except Exception:pass
        time.sleep(2+3*i)
    return -1
J=[(T,k) for T in C for k in C[T]]
with ThreadPoolExecutor(5) as p:R=list(p.map(g,J))
print(len(J),'got',R.count(1),'lost',R.count(-1))
