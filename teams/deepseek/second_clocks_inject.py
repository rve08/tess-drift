"""Planted steady pulsation control: inject a constant-phase sinusoid into
real TESS time sampling and real per-sector noise level, then run the same
full-data harmonics fit and wrapped phase regression."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd
from astropy.io import fits
from second_clocks_phasefit import get_eclipses, grid_fit

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"second_clocks"; OUT=TEAM/"second_clock_results"
CFG={255921197:dict(P=1.7785206,K=80,f=18.730354761,A=0.002968),
     202490797:dict(P=1.696279,K=100,f=6.348185713,A=0.000444)}

def main():
    rng=np.random.default_rng(77123); E=get_eclipses(); rows=[]
    pm=pd.read_csv(OUT/"puls_full_raw.csv")
    for tic,cfg in CFG.items():
        m=pd.read_csv(CACHE/f"lc_files_{tic}.csv"); secs=[]
        for _,r in m.sort_values("sector").iterrows():
            with fits.open(r.path) as h:
                d=h[1].data; q=np.asarray(d["QUALITY"]); t=np.asarray(d["TIME"],float)
                fl=np.asarray(d["PDCSAP_FLUX"],float)
                g=(q==0)&np.isfinite(t)&np.isfinite(fl)&(fl>0)
                sig=float(pm[(pm.tic==tic)&(pm.sector==int(r.sector))].resid_rms.iloc[0])
                secs.append(dict(sector=int(r.sector),t=t[g],sig=sig))
        print("TIC",tic,"sectors",len(secs),"sigma range",min(s["sig"] for s in secs),max(s["sig"] for s in secs),flush=True)
        f0=cfg["f"]; P=cfg["P"]; K=cfg["K"]; A=cfg["A"]; a0=2*np.pi*f0/86400
        for seed in range(8):
            phi0=float(rng.uniform(0,2*np.pi)); theta=[]; tmid=[]; amps=[]
            for s in secs:
                t=s["t"]
                y=A*np.cos(2*np.pi*f0*t+phi0)+rng.normal(0,s["sig"],len(t))
                x=(t-t.mean())/np.ptp(t); cols=[np.ones(len(t)),x,x*x,x**3]
                for k in range(1,K+1): cols += [np.cos(2*np.pi*k*t/P),np.sin(2*np.pi*k*t/P)]
                cols += [np.cos(2*np.pi*f0*t),np.sin(2*np.pi*f0*t)]
                X=np.column_stack(cols); co=np.linalg.lstsq(X,y,rcond=None)[0]
                c,qv=co[-2:]; theta.append(np.arctan2(qv,c)); amps.append(np.hypot(c,qv)); tmid.append(np.median(t))
            tmid=np.array(tmid); theta=np.array(theta); tt=tmid-tmid.mean(); e=E[tic].loc[[s["sector"] for s in secs]].values
            # small-search because exact planted f is f0; still allow ratio -2..2 to detect false negatives
            d=grid_fit(theta,tt,e,f0,bs=np.linspace(-.002,.002,81),rs=np.linspace(-2,2,401))
            rows.append(dict(tic=tic,seed=seed,f=f0,A=A,R=d["R"],b=d["b"],r=d["r"],rms_rad=d["rms_rad"],amp_mean=float(np.mean(amps)),phi0=phi0))
            print(" seed",seed,"R",round(d["R"],5),"r",round(d["r"],4),"b",round(d["b"],7),"rmsrad",round(d["rms_rad"],5),flush=True)
            if seed==0:
                np.savez(OUT/f"injected_theta_{tic}.npz",theta=theta,tmid=tmid,amp=np.array(amps),e=e,phi0=phi0,f0=f0)
        q=pd.DataFrame([r for r in rows if r["tic"]==tic])
        print("SUMMARY TIC",tic,"r mean/std/min/max",q.r.mean(),q.r.std(ddof=1),q.r.min(),q.r.max(),flush=True)
    pd.DataFrame(rows).to_csv(OUT/"injection_summary.csv",index=False)

if __name__=="__main__":
    main()
