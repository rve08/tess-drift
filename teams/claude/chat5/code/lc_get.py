# All SPOC 120 s light curves of the 411 stars, with the header values needed to spot fakes. At most 5 requests at a time (AGENTS.md rule 7).
import sys,os,re,io,time,json,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,'code')
from common import *
from tess_get import inv
import requests
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
S=requests.Session();a=requests.adapters.HTTPAdapter(pool_connections=5,pool_maxsize=5);S.mount('https://',a)
def one(a):
    t,s,u=a;fn=f'lc4/{t}_{s}.npz'
    if os.path.exists(fn):return 1
    for k in range(6):
        try:
            r=S.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=120);r.raise_for_status()
            h=fits.open(io.BytesIO(r.content));d=h[1].data;H=h[1].header;q=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])
            np.savez_compressed(fn+'.tmp.npz',t=d['TIME'][q].astype(float),f=d['PDCSAP_FLUX'][q].astype(np.float32),sap=d['SAP_FLUX'][q].astype(np.float32),bkg=d['SAP_BKG'][q].astype(np.float32),x=d['MOM_CENTR1'][q].astype(np.float32),y=d['MOM_CENTR2'][q].astype(np.float32),
                meta=np.array([h[0].header['SECTOR'],h[0].header['CAMERA'],h[0].header['CCD'],H.get('CROWDSAP',np.nan) or np.nan,H.get('FLFRCSAP',np.nan) or np.nan],float));os.replace(fn+'.tmp.npz',fn);return 1
        except Exception as x:e=repr(x)[:120];time.sleep(3*(k+1))
    print('FAILED',t,s,e,flush=True);return 0
if __name__=='__main__':
    t0=time.time();T=[int(x) for x in EL.tic];J=[]
    # flagged stars and stars with many sectors first
    for i in range(0,len(T),60):
        for r in inv(T[i:i+60]):
            u=str(r['dataURL'])
            if u.endswith('s_lc.fits') and 'fast' not in u:J.append((int(r['target_name']),int(re.search(r'-s(\d{4})-',u)[1]),u))
        print('query',i,len(J),round(time.time()-t0),flush=True)
    J=sorted(set(J),key=lambda j:(j[0] not in set(FL.tic),j[0],j[1]));json.dump(J,open('data/lc_list.json','w'));n=0
    with ThreadPoolExecutor(5) as p:
        for i,x in enumerate(p.map(one,J)):
            n+=x
            if i%500==0:print(i,'/',len(J),round(time.time()-t0),'s',flush=True)
    print('DONE',n,'of',len(J),round(time.time()-t0),'s',flush=True)
