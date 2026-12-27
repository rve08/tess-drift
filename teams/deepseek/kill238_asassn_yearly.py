"""ASAS-SN-only yearly eclipse phase shifts for TIC 238878215."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd
from kill238_asassn_times import T,P0,fit_shift,tval

TEAM=pathlib.Path(__file__).resolve().parent
OUT=TEAM/"kill_238878215_results"; CACHE=TEAM/"cache"/"kill_238878215"
YB={2014:(-300,24),2015:(24,389),2016:(389,754),2017:(754,1119),2018:(1119,1484),
    2019:(1484,1849),2020:(1849,2215),2021:(2215,2580),2022:(2580,2945),
    2023:(2945,3310),2024:(3310,3676),2025:(3676,4041),2026:(4041,4406)}

def main():
    p=CACHE/"asassn.csv"; lines=open(p,encoding="utf8").read().splitlines()
    hi=next(i for i,l in enumerate(lines) if not l.startswith("#"))
    d=pd.read_csv(p,skiprows=hi,comment="#"); d["btjd"]=d.bjd-2457000
    d=d[(d.quality==0)&(d.detected==True)&np.isfinite(d.mag)&(d.mag>0)&np.isfinite(d.mag_err)&(d.mag_err>0)].copy()
    rows=[]
    for band in ["g","V"]:
        db=d[d.band==band]; med=np.median(db.mag.values)
        for year,(lo,hi) in YB.items():
            z=db[(db.btjd>=lo)&(db.btjd<hi)]
            if len(z)<30: continue
            t=z.btjd.values.astype(float); y=10**(-0.4*(z.mag.values-med))-1.0; sig=.921034*z.mag_err.values
            grid=np.linspace(-.3,.3,601); vals=[fit_shift(t,y,sig,T,dd)[0] for dd in grid]; j=int(np.argmin(vals))
            delta=grid[j]; fine=np.linspace(delta-.003,delta+.003,121); vv=[fit_shift(t,y,sig,T,dd)[0] for dd in fine]; jj=int(np.argmin(vv)); delta=fine[jj]
            chi,co=fit_shift(t,y,sig,T,delta); A=float(co[3]);
            ph=(t/P0)%1; h=1e-4; dv=(tval(ph-delta+h,T)-tval(ph-delta-h,T))/(2*h); xx=(t-t.mean())/max(np.ptp(t),1.0); tv=tval(ph-delta,T)
            X=np.column_stack([np.ones(len(t)),xx,xx*xx,tv,-A*dv]); w=1/sig
            sol=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0]; rr=(y-X@sol)*w; s2=float(rr@rr/max(1,len(t)-X.shape[1])); cov=s2*np.linalg.inv((X*w[:,None]).T@(X*w[:,None])); se=np.sqrt(np.diag(cov))
            delta += float(sol[4])
            rows.append(dict(band=band,year=year,tmid=float(np.median(t)),N=int(len(t)),delta=float(delta),
                             delta_se=float(se[4]),oc_s=float(delta*P0*86400),oc_err_s=float(se[4]*P0*86400),amp=A,
                             resid=float(np.std(y-X@sol)),chi_red=s2))
            print(band,year,"N",len(t),"delta",round(delta,5),"se",round(float(se[4]),5),"OC",round(delta*P0*86400,1),"+/-",round(float(se[4]*P0*86400),1),"amp",round(A,3),"rms",round(float(np.std(y-X@sol)),4),flush=True)
    pd.DataFrame(rows).to_csv(OUT/"asassn_oc_yearly.csv",index=False)

if __name__=="__main__": main()
