"""Download/copy all QLP light curves for the pre-registered best-200 sample.
At most 5 concurrent MAST requests; raw files stay in teams/deepseek/cache/turning_orbits/qlp/.
"""
from __future__ import annotations
import os,sys,json,time,shutil,requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import pandas as pd
TEAM=Path(__file__).resolve().parent
OUT=TEAM/'cache'/'turning_orbits'/'qlp'; OUT.mkdir(parents=True,exist_ok=True)
S=pd.read_csv(TEAM/'turning_sample_selection.csv'); TOP=S[S.take200].reset_index(drop=True)
# build file lookup in other caches (read-only)
need={}
for i,r in TOP.iterrows():
    o=json.loads(r.obs)
    for sec,v in o.items():
        if isinstance(v,dict) and 'qlp' in v:
            fn=v['qlp'][0]
            if fn.endswith('.fits'): need.setdefault(fn,[]).append((int(r.tic),int(float(sec)),r.ra,r.dec))
# search only known gpt length cache for copies
local={}
for root,dirs,files in os.walk(TEAM.parent/'gpt'/'cache'/'length'):
    dirs[:]=[d for d in dirs if d not in ('.venv','__pycache__')]
    for f in files:
        if f in need: local[f]=os.path.join(root,f)

def uri(fn):
    # hlsp_qlp_tess_ffi_s0053-0000000237195907_tess_v01_llc.fits
    try:
        sec=int(fn.split('_s')[1].split('-')[0]); tic=int(fn.split('-')[1].split('_')[0])
    except Exception:
        return None
    a=f'{tic:016d}'
    return f'mast:HLSP/qlp/s{sec:04d}/{a[:4]}/{a[4:8]}/{a[8:12]}/{a[12:16]}/{fn}'

def get(item):
    fn,meta=item; dest=OUT/fn
    if dest.exists() and dest.stat().st_size>1000: return fn,'exists',dest.stat().st_size
    if fn in local:
        shutil.copy2(local[fn],dest); return fn,'copy',dest.stat().st_size
    u='https://mast.stsci.edu/api/v0.1/Download/file'; ur=uri(fn)
    if not ur: return fn,'badname',0
    for k in range(4):
        try:
            r=requests.get(u,params={'uri':ur},timeout=90)
            if r.status_code==200 and r.content[:6]==b'SIMPLE':
                tmp=dest.with_suffix('.part'); tmp.write_bytes(r.content); tmp.replace(dest)
                return fn,'download',len(r.content)
            if r.status_code==404: return fn,'404',0
            time.sleep(2+2*k)
        except Exception as e:
            time.sleep(2+2*k)
    return fn,'FAIL',0

def main():
    items=list(need.items()); print('need files',len(items),'local copies known',sum(fn in local for fn in need),flush=True)
    rows=[];t0=time.time()
    with ThreadPoolExecutor(max_workers=5) as ex:
        fut={ex.submit(get,it):it for it in items}
        for k,f in enumerate(as_completed(fut)):
            fn,status,sz=f.result(); rows.append(dict(file=fn,status=status,size=sz))
            if (k+1)%100==0: print(k+1,'/',len(items),'sec',round(time.time()-t0),'status',pd.Series([q['status'] for q in rows]).value_counts().to_dict(),flush=True)
            if (k+1)%25==0: pd.DataFrame(rows).to_csv(TEAM/'turn_download_status.csv',index=False)
    pd.DataFrame(rows).to_csv(TEAM/'turn_download_status.csv',index=False)
    print(pd.Series([q['status'] for q in rows]).value_counts().to_dict(),'seconds',time.time()-t0)

if __name__=='__main__': main()
