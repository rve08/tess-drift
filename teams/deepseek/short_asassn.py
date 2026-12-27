"""Direct ASAS-SN timing fit for TIC 249892331."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"kill_249892331"; OUT=TEAM/"kill_249892331_results"
T=np.load(OUT/"inner_template.npz");W=T["wave"];PIN=float(T["Pinner"]);NP=len(W)

def wval(ph):
    x=(ph%1.0)*NP; i=np.floor(x).astype(int)%NP; f=x-np.floor(x)
    return W[i]*(1-f)+W[(i+1)%NP]*f

def load():
    p=CACHE/"asassn.csv";lines=open(p,encoding="utf8").read().splitlines()
    hi=next(i for i,l in enumerate(lines) if not l.startswith("#"))
    d=pd.read_csv(p,skiprows=hi,comment="#");d["btjd"]=d.bjd-2457000
    d=d[(d.quality==0)&(d.detected==True)&np.isfinite(d.mag)&(d.mag>0)&np.isfinite(d.mag_err)&(d.mag_err>0)].copy()
    d["medi"]=d.groupby("band").mag.transform("median");d["flux"]=10**(-.4*(d.mag-d.medi))-1
    return d

def fit_fixedP(t,y,sig,cam,t0,P,starts):
    def res(p):
        A,B,d0,d1=p
        delay=d0+d1*(t-t0)/1000.0+A*np.sin(2*np.pi*t/P)+B*np.cos(2*np.pi*t/P)
        temp=wval(t/PIN-delay/(PIN*86400.0));x=(t-t0)/1000.0
        X=np.column_stack([np.ones(len(t)),x,x*x,(cam=="bq").astype(float),temp])
        co=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None)[0]
        return (y-X@co)/sig
    best=None
    for p0 in starts:
        try:
            sol=least_squares(res,p0,bounds=([-30000,-30000,-5000,-2000],[30000,30000,5000,2000]),max_nfev=500,xtol=1e-10,ftol=1e-10)
            chi=float(sol.fun@sol.fun)
            if best is None or chi<best[0]:best=(chi,sol.x)
        except Exception as e:pass
    return best

def main():
    d=load()
    for band in ["g","V"]:
        z=d[d.band==band];t=z.btjd.values.astype(float);y=z.flux.values;sig=.921034*z.mag_err.values;t0=t.mean();cam=z.camera.astype(str).values
        # baseline no outer
        def res0(p):
            d0,d1=p;temp=wval(t/PIN-(d0+d1*(t-t0)/1000.)/(PIN*86400));x=(t-t0)/1000.
            X=np.column_stack([np.ones(len(t)),x,x*x,(cam=="bq").astype(float),temp]);co=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None)[0];return (y-X@co)/sig
        s0=least_squares(res0,[0,0],max_nfev=200);chi0=float(s0.fun@s0.fun);print("\n",band,"N",len(t),"no-outer chi",chi0,"weights rms",np.std(s0.fun),flush=True)
        starts=[(0,0,0,0),(5000,0,0,0),(-5000,0,0,0),(0,5000,0,0),(0,-5000,0,0),(3000,3000,0,0),(-3000,-3000,0,0)]
        for P in [20,28.93,29.5,50,58,95,104.8,120,147,189,190,191,200,250,300,379,380,400,500,1000]:
            rt=fit_fixedP(t,y,sig,cam,t0,P,starts)
            if rt:
                chi,p=rt;print(band,"P",P,"chi",round(chi,1),"dchi",round(chi0-chi,1),"amp_s",round(np.hypot(p[0],p[1]),1),"A,B,d0,d1",np.round(p,1),flush=True)

if __name__=="__main__": main()
