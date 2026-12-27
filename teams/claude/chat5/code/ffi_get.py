import sys,os,io,requests,time,numpy as np
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
T=int(sys.argv[1]);d=f'{T:016d}';dd='/'.join(d[i:i+4] for i in range(0,16,4))
def g(a):
    k,s=a;f=f'ffi/{T}_{k}_{s}.npz'
    if os.path.exists(f):return (k,s)
    u=f'mast:HLSP/tess-spoc/s{s:04d}/target/{dd}/hlsp_tess-spoc_tess_phot_{d}-s{s:04d}_tess_v1_lc.fits' if k=='spoc' else f'mast:HLSP/qlp/s{s:04d}/{dd}/hlsp_qlp_tess_ffi_s{s:04d}-{d}_tess_v01_llc.fits'
    for _ in range(3):
        try:
            r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=90)
            if r.status_code!=200 or r.content[:6]!=b'SIMPLE':return None
            h=fits.open(io.BytesIO(r.content))[1].data;n=h.columns.names;y=h['PDCSAP_FLUX'] if k=='spoc' else h['SAP_FLUX'];q=h['QUALITY']==0 if 'QUALITY' in n else np.ones(len(h),bool);t=h['TIME'];m=q&np.isfinite(t)&np.isfinite(y);np.savez(f,t=t[m].astype(float),f=y[m].astype(float));return (k,s)
        except Exception:time.sleep(3)
with ThreadPoolExecutor(4) as p:print(T,[x for x in p.map(g,[(k,s) for s in range(1,101) for k in('spoc','qlp')]) if x])
