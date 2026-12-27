"""Wrapped-phase regression theta = c + b*t + (2*pi*f/86400)*r*eclipse_delay."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM=pathlib.Path(__file__).resolve().parent
OUT=TEAM/"second_clock_results"

def get_eclipses():
    em=pd.read_csv(OUT/"eclipse_sector_centers.csv"); E={}
    for tic in [255921197,202490797]:
        e=em[em.tic==tic].copy()
        if tic==255921197:
            e["kind"]=np.where(e.phase<.75,"L","U"); arr=[]
            for k,x in e.groupby("kind"):
                co=np.polyfit(x.cycle,x.time_btjd,1)
                arr.append(x[["sector"]].assign(res=(x.time_btjd-np.polyval(co,x.cycle))*86400))
            E[tic]=pd.concat(arr).groupby("sector").res.mean()
        else:
            co=np.polyfit(e.cycle,e.time_btjd,1)
            e["res"]=(e.time_btjd-np.polyval(co,e.cycle))*86400
            E[tic]=e.set_index("sector").res
    return E

def grid_fit(theta,t,e,f0,bs=None,rs=None):
    a0=2*np.pi*f0/86400.0
    if bs is None: bs=np.linspace(-.02,.02,401)
    if rs is None: rs=np.linspace(-10,10,1001)
    best=(0.0,0.0,0.0)
    for b in bs:
        ph=(theta-b*t)[None,:]-(rs[:,None]*a0*e[None,:])
        z=np.abs(np.mean(np.exp(1j*ph),axis=1)); j=int(np.argmax(z))
        if z[j]>best[0]: best=(float(z[j]),float(b),float(rs[j]))
    R0,b0,r0=best
    def res(p):
        c,b,r=p
        return ((theta-c-b*t-r*a0*e+np.pi)%(2*np.pi))-np.pi
    sol=least_squares(res,[float(np.angle(np.mean(np.exp(1j*(theta-b0*t-r0*a0*e))))),b0,r0],max_nfev=1000)
    rr=res(sol.x)
    R=float(abs(np.mean(np.exp(1j*(theta-sol.x[1]*t-sol.x[2]*a0*e)))))
    return dict(R=R,c=float(sol.x[0]),b=float(sol.x[1]),r=float(sol.x[2]),
                rms_rad=float(rr.std()),max_rad=float(np.max(np.abs(rr))),
                delay_rms_s=float(rr.std()/(2*np.pi*f0)*86400))

def load_and_fit():
    pm=pd.read_csv(OUT/"puls_full_raw.csv"); E=get_eclipses(); rows=[]
    for tic in [255921197,202490797]:
        for f0,x in pm[pm.tic==tic].groupby("grid_f"):
            x=x.sort_values("tmid"); tt=x.tmid.values-x.tmid.mean()
            theta=x.theta.values; e=E[tic].loc[x.sector.astype(int).values].values
            d=grid_fit(theta,tt,e,f0); d.update(tic=tic,f=f0,n=len(x))
            rows.append(d); print("TIC",tic,"f",f0,d,flush=True)
    pd.DataFrame(rows).to_csv(OUT/"phasefit_summary.csv",index=False)

if __name__=="__main__":
    load_and_fit()
