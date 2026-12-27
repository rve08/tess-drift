"""Own TESS eclipse timing of TIC 238878215 (sound TESS-SPOC + safe QLP 94-96)."""
from __future__ import annotations
import json, pathlib
import numpy as np
import pandas as pd
from astropy.io import fits

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"kill_238878215"; OUT=TEAM/"kill_238878215_results"; OUT.mkdir(exist_ok=True)
FREQ=2.846718
P0=1/FREQ

def load(r):
    with fits.open(r.path) as h:
        d=h[1].data; names=d.names; q=np.asarray(d["QUALITY"]).astype(np.int64)
        t=np.asarray(d["TIME"],float)
        fc="PDCSAP_FLUX" if "PDCSAP_FLUX" in names and np.isfinite(np.asarray(d["PDCSAP_FLUX"],float)).sum()>100 else "DET_FLUX"
        f=np.asarray(d[fc],float); g=(q==0)&np.isfinite(t)&np.isfinite(f)&(f>0)
        return t[g],f[g]/np.median(f[g])-1

def main():
    m=pd.read_csv(CACHE/"lc_files.csv"); rows=[]; waves={}
    for _,r in m.sort_values("sector").iterrows():
        t,y=load(r); x=(t-t.mean())/np.ptp(t); K=8
        cols=[np.ones(len(t)),x]
        for k in range(1,K+1): cols += [np.cos(2*np.pi*k*FREQ*t),np.sin(2*np.pi*k*FREQ*t)]
        X=np.column_stack(cols); co=np.linalg.lstsq(X,y,rcond=None)[0]; res=y-X@co
        N=4000; ph=np.arange(N)/N; arr=np.zeros(N)
        for k in range(1,K+1): arr += co[2+2*(k-1)]*np.cos(2*np.pi*k*ph)+co[2+2*(k-1)+1]*np.sin(2*np.pi*k*ph)
        cand=[]
        for j in range(N):
            if arr[j]<=arr[(j-1)%N] and arr[j]<arr[(j+1)%N] and arr[j]<-.01:
                y0,y1,y2=arr[(j-1)%N],arr[j],arr[(j+1)%N]; den=y0-2*y1+y2
                d=0.5*(y0-y2)/den if den>0 else 0; d=float(np.clip(d,-.5,.5))
                cen=(j+d)/N%1;dep=-(y1-.25*(y0-y2)*d);cand.append((cen,dep))
        # keep up to two strongest separated by >.2 phase
        cand=sorted(cand,key=lambda q:-q[1]); sel=[]
        for c in cand:
            if all(abs(((c[0]-s[0]+.5)%1)-.5)>.2 for s in sel): sel.append(c)
            if len(sel)==2: break
        sel=sorted(sel,key=lambda q:-q[1]) # primary deeper first
        tmid=float(np.median(t))
        for q,(cen,dep) in enumerate(sel):
            n=int(np.rint(tmid/P0-cen)); tobs=P0*(n+cen)
            rows.append(dict(tic=238878215,sector=int(r.sector),provenance=r.provenance_name,exptime=float(r.exptime),
                             kind="primary" if q==0 else "secondary",phase=float(cen),depth=float(dep),
                             cycle=n,time_btjd=float(tobs),tmid=tmid,resid_rms=float(res.std()),N=len(t)))
            print(int(r.sector),q,"phase",round(cen,5),"depth",round(dep,4),"Ncyc",n,"time",round(tobs,4),"res",round(float(res.std()),5),flush=True)
        waves[str(int(r.sector))]=arr
    pd.DataFrame(rows).to_csv(OUT/"tess_eclipse_times.csv",index=False)
    np.savez_compressed(OUT/"tess_waveforms.npz",**waves)

if __name__=="__main__": main()
