"""Joint multi-mode full-light-curve fit for additional star1 pulsation modes."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd
from astropy.io import fits
from second_clocks_phasefit import get_eclipses,grid_fit

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"second_clocks"; OUT=TEAM/"second_clock_results"
tic=255921197; P=1.7785206; K=80
modes=[18.730354761,19.226977,18.861146,18.597666,21.621567,16.273705,24.135164,34.929046,46.531718,37.025056,40.595841,49.246056]

def main():
    m=pd.read_csv(CACHE/f"lc_files_{tic}.csv"); rows=[]
    for _,r in m.sort_values("sector").iterrows():
        with fits.open(r.path) as h:
            d=h[1].data; q=np.asarray(d["QUALITY"]); t=np.asarray(d["TIME"],float)
            fl=np.asarray(d["PDCSAP_FLUX"],float); g=(q==0)&np.isfinite(t)&np.isfinite(fl)&(fl>0)
            t=t[g]; y=fl[g]/np.median(fl[g])-1
        x=(t-t.mean())/np.ptp(t); cols=[np.ones(len(t)),x,x*x,x**3]
        for k in range(1,K+1): cols += [np.cos(2*np.pi*k*t/P),np.sin(2*np.pi*k*t/P)]
        for f in modes: cols += [np.cos(2*np.pi*f*t),np.sin(2*np.pi*f*t)]
        X=np.column_stack(cols); co=np.linalg.lstsq(X,y,rcond=None)[0]; base=len(co)-2*len(modes)
        for j,f in enumerate(modes):
            rows.append(dict(f=f,sector=int(r.sector),tmid=float(np.median(t)),
                             c=co[base+2*j],s=co[base+2*j+1]))
    D=pd.DataFrame(rows); E=get_eclipses()[tic]; fitrows=[]
    for f,x in D.groupby("f"):
        x=x.sort_values("sector"); tt=x.tmid.values-x.tmid.mean(); theta=np.arctan2(x.s,x.c).values
        e=E.loc[x.sector.astype(int).values].values
        d=grid_fit(theta,tt,e,f); d.update(f=f,amp=float(np.hypot(x.c,x.s).mean())); fitrows.append(d)
        print(f,d,flush=True)
    pd.DataFrame(fitrows).to_csv(OUT/"star1_multimode_timing.csv",index=False)

if __name__=="__main__": main()
