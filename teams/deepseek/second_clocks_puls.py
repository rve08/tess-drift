"""Pulsation frequency refinement and per-sector phase timing outside eclipses."""
from __future__ import annotations
import pathlib, json, pickle
import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import minimize_scalar

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"second_clocks"
OUT=TEAM/"second_clock_results"; OUT.mkdir(exist_ok=True)
CFG={
 255921197:dict(P=1.7785206, modes=[18.728]),
 202490797:dict(P=1.696279, modes=[6.352,5.112,3.944,19.816,6.072]),
}

def load_residuals():
    meas=pd.read_csv(OUT/"eclipse_sector_centers.csv")
    all={}
    for tic,cfg in CFG.items():
        m=pd.read_csv(CACHE/f"lc_files_{tic}.csv"); P=cfg["P"]
        secs=[]
        for _,r in m.sort_values("sector").iterrows():
            with fits.open(r.path) as h:
                d=h[1].data; q=np.asarray(d["QUALITY"]); t=np.asarray(d["TIME"],float)
                fl=np.asarray(d["PDCSAP_FLUX"],float)
                g=(q==0)&np.isfinite(t)&np.isfinite(fl)&(fl>0)
                t=t[g]; y=fl[g]/np.median(fl[g])-1
            cts=meas[(meas.tic==tic)&(meas.sector==int(r.sector))].phase.values
            ph=(t/P)%1.0; mask=np.ones(len(t),bool)
            half=.075 if tic==255921197 else .055
            for c in cts: mask &= np.abs(((ph-c+.5)%1)-.5)>half
            t=t[mask]; y=y[mask]; x=(t-t.mean())/np.ptp(t)
            cols=[np.ones(len(t)),x,x*x,x**3]
            for k in range(1,9): cols += [np.cos(2*np.pi*k*t/P),np.sin(2*np.pi*k*t/P)]
            X=np.column_stack(cols); co=np.linalg.lstsq(X,y,rcond=None)[0]
            res=y-X@co
            secs.append(dict(sector=int(r.sector),t=t,res=res,rms=float(res.std()),n=int(len(t))))
        all[tic]=secs
    return all

def sumpower(secs,f):
    total=0.0
    for s in secs:
        t=s["t"]; r=s["res"]
        C=np.cos(2*np.pi*f*t); S=np.sin(2*np.pi*f*t)
        cc=C@C; ss=S@S; cs=C@S; rc=C@r; rs=S@r
        det=cc*ss-cs*cs
        c=(rc*ss-rs*cs)/det; q=(rs*cc-rc*cs)/det
        total += (c*rc+q*rs)
    return float(total)

def main():
    allsec=load_residuals()
    with open(OUT/"puls_residuals.pkl","wb") as h: pickle.dump(allsec,h)
    results=[]
    for tic,cfg in CFG.items():
        secs=allsec[tic]
        print("\nTIC",tic,flush=True)
        for f0 in cfg["modes"]:
            opt=minimize_scalar(lambda f:-sumpower(secs,f),bounds=(f0-.015,f0+.015),method="bounded",options={"xatol":1e-8})
            f=float(opt.x); p=float(-opt.fun)
            print("\nMODE grid",f0,"refined f",f,"period_h",24/f,"sumpower",p,flush=True)
            # per-sector linear sinusoid coefficients at refined f
            for s in secs:
                t=s["t"]; r=s["res"]; C=np.cos(2*np.pi*f*t); S=np.sin(2*np.pi*f*t)
                cc=C@C; ss=S@S; cs=C@S; rc=C@r; rs=S@r; det=cc*ss-cs*cs
                c=(rc*ss-rs*cs)/det; q=(rs*cc-rc*cs)/det
                amp=np.hypot(c,q); theta=np.arctan2(q,c)
                results.append(dict(tic=tic,grid_f=f0,f_ref=f,sector=s["sector"],tmid=float(np.median(t)),
                                    amp=float(amp),theta=float(theta),n=s["n"],rms=s["rms"]))
                print(int(s["sector"]),"tmid",round(float(np.median(t)),3),"amp",round(float(amp),6),"theta",round(float(theta),5),flush=True)
    pd.DataFrame(results).to_csv(OUT/"puls_modes_raw.csv",index=False)

if __name__=="__main__":
    main()
