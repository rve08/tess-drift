"""Direct ASAS-SN timing fit for the outer lap of TIC 445629492."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"tight_triple"; OUT=TEAM/"tight_triple_results"
T=np.load(OUT/"inner_template.npz"); W=T["wave"]; PIN=float(T["Pinner"]); NP=len(W)

def wval(phase):
    x=(phase%1.0)*NP; i=np.floor(x).astype(int)%NP; f=x-np.floor(x)
    return W[i]*(1-f)+W[(i+1)%NP]*f

def load():
    p=CACHE/"asassn.csv"; lines=open(p,encoding="utf8").read().splitlines()
    hi=next(i for i,l in enumerate(lines) if not l.startswith("#"))
    d=pd.read_csv(p,skiprows=hi,comment="#"); d["btjd"]=d.bjd-2457000
    d=d[(d.quality==0)&(d.detected==True)&np.isfinite(d.mag)&(d.mag>0)&np.isfinite(d.mag_err)&(d.mag_err>0)].copy()
    d["medi"]=d.groupby("band").mag.transform("median")
    d["flux"]=10**(-0.4*(d.mag-d.medi))-1.0
    return d

def model(p, t, flux, t0, cam):
    P,A,B,d0,d1=p
    delay=(d0+d1*(t-t0)/1000.0+A*np.sin(2*np.pi*t/P)+B*np.cos(2*np.pi*t/P))
    phase=t/PIN-delay/(PIN*86400.0)
    temp=wval(phase)
    x=(t-t0)/1000.0
    return temp,x

def fit(t,y,sig,t0,cam,Pinit,Ainit,Binit):
    # variable projection: linear amplitude/baseline for each nonlinear P,A,B,d0,d1
    def resid(p):
        temp,x=model(p,t,y,t0,cam)
        X=np.column_stack([np.ones(len(t)),x,x*x,(cam=="bq").astype(float),temp])
        co=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None)[0]
        return (y-X@co)/sig
    sol=least_squares(resid,[Pinit,Ainit,Binit,0,0],bounds=([20,-10000,-10000,-5000,-2000],[500,10000,10000,5000,2000]),max_nfev=1000,xtol=1e-10,ftol=1e-10)
    return sol,resid(sol.x)

def main():
    d=load()
    for band in ["g","V"]:
        z=d[d.band==band]; t=z.btjd.values.astype(float); y=z.flux.values; sig=0.921034*z.mag_err.values; t0=t.mean(); cam=z.camera.astype(str).values
        # fit no outer sinus first
        def resid0(p):
            P,A,B,d0,d1=p; temp=wval(t/PIN-(d0+d1*(t-t0)/1000.0)/(PIN*86400.0)); x=(t-t0)/1000.0
            X=np.column_stack([np.ones(len(t)),x,x*x,(cam=="bq").astype(float),temp]);co=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None)[0];return (y-X@co)/sig
        # use same variable projection but A,B fixed0 handled through fit starting; compare chi
        for P0 in ([109,108.3,153,84,130,220,300] if band=="g" else [109,108.3,153,84]):
            for sg in [(560,570),(-560,-570),(560,-570),(-560,570),(300,300),(-300,300)]:
                try:
                    sol,rr=fit(t,y,sig,t0,cam,P0,sg[0],sg[1]); chi=float(rr@rr)
                    print(band,"Pinit",P0,"sg",sg,"->P",round(float(sol.x[0]),4),"A,B,d0,d1",np.round(sol.x[1:],2),"chi",round(chi,2),"rms_sig",round(float(np.std(rr)),1),flush=True)
                except Exception as e: print("FAIL",band,P0,sg,e)
        # store best by lin
    # no outer chi reference via least squares grid

if __name__=="__main__": main()
