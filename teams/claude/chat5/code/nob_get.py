import sys,os,io,csv,requests,time,json,numpy as np
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/mnt/user-data/uploads/tess-drift/teams/claude/chat4/qlp_clock')
from qlp_time import true_time
S=list(csv.DictReader(open('nob/stars.csv')));os.makedirs('nob/lc',exist_ok=True)
BAD={14,15,80,85,100,101,102,103,104}
C=json.load(open('nob/sectors.json')) if os.path.exists('nob/sectors.json') else {}
def get(u,p,n=4):
    for i in range(n):
        try:
            r=requests.get(u,params=p,timeout=90)
            if r.status_code in(200,404):return r
        except Exception:pass
        time.sleep(2+3*i)
    return None
def sec(s):
    if s['tic'] in C:return
    r=get('https://mast.stsci.edu/tesscut/api/v0.1/sector',dict(ra=s['ra'],dec=s['dec']))
    if r is not None and r.status_code==200:C[s['tic']]=sorted({int(x['sector']) for x in r.json()['results']})
def one(a):
    s,k=a;T=int(s['tic'])
    if any(os.path.exists(f'nob/lc/{T}_{x}_{k}.npz') for x in('spoc','qlp','none')):return
    d=f'{T:016d}';dd='/'.join(d[i:i+4] for i in range(0,16,4));lost=False
    for x in('spoc','qlp'):
        u=f'mast:HLSP/tess-spoc/s{k:04d}/target/{dd}/hlsp_tess-spoc_tess_phot_{d}-s{k:04d}_tess_v1_lc.fits' if x=='spoc' else f'mast:HLSP/qlp/s{k:04d}/{dd}/hlsp_qlp_tess_ffi_s{k:04d}-{d}_tess_v01_llc.fits'
        r=get('https://mast.stsci.edu/api/v0.1/Download/file',dict(uri=u))
        if r is None:lost=True;continue
        if r.status_code!=200 or r.content[:6]!=b'SIMPLE':continue
        try:
            h=fits.open(io.BytesIO(r.content))[1].data;n=h.columns.names;y=h['PDCSAP_FLUX'] if x=='spoc' else h['SAP_FLUX'];q=h['QUALITY']==0;t=h['TIME'].astype(float)
            if x=='spoc' and not np.isfinite(y).any():y=h['SAP_FLUX']
            if x=='qlp':
                q=(h['QUALITY']&(1|2|4|8|16|32|128|512|1024|2048|4096))==0
                if k in BAD:t=np.asarray(true_time(k,h['CADENCENO'],float(s['ra']),float(s['dec'])),float)
            m=q&np.isfinite(t)&np.isfinite(y)
            if m.sum()<200:continue
            np.savez(f'nob/lc/{T}_{x}_{k}.npz',t=t[m],f=y[m].astype(float));return
        except Exception as e:print(T,k,x,repr(e)[:100],flush=True);lost=True
    if not lost:np.savez(f'nob/lc/{T}_none_{k}.npz')
with ThreadPoolExecutor(4) as p:list(p.map(sec,S))
json.dump(C,open('nob/sectors.json','w'))
J=[(s,k) for s in S for k in C.get(s['tic'],[])];print(len(C),'stars',len(J),'star-sectors',flush=True)
t0=time.time()
with ThreadPoolExecutor(5) as p:
    for i,_ in enumerate(p.map(one,J)):
        if i%100==0:print(i,round(time.time()-t0),flush=True)
print('done',flush=True)
