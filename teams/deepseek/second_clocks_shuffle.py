"""Shuffled-eclipse-delay control for the wrapped pulsation-clock regression."""
from __future__ import annotations
import pathlib, json
import numpy as np
import pandas as pd
from second_clocks_phasefit import get_eclipses

TEAM=pathlib.Path(__file__).resolve().parent; OUT=TEAM/"second_clock_results"
PM=pd.read_csv(OUT/"puls_full_raw.csv"); E=get_eclipses()
MODES=[(255921197,18.730354761),(202490797,6.070692191),(202490797,6.348185713),(202490797,19.819000474)]

def maxR(theta,t,e,f0,bs,rs):
    a0=2*np.pi*f0/86400.0; best=(0.0,0.0,0.0)
    for b in bs:
        ph=(theta-b*t)[None,:]-(rs[:,None]*a0*e[None,:])
        z=np.abs(np.mean(np.exp(1j*ph),axis=1)); j=int(np.argmax(z))
        if z[j]>best[0]: best=(float(z[j]),float(b),float(rs[j]))
    return best

def main():
    rng=np.random.default_rng(20261225)
    bs=np.linspace(-.02,.02,201); rs=np.linspace(-10,10,201)
    Nperm=300; rows=[]
    for tic,f0 in MODES:
        x=PM[(PM.tic==tic)&np.isclose(PM.grid_f,f0)].sort_values("tmid")
        t=x.tmid.values-x.tmid.mean(); th=x.theta.values; e=E[tic].loc[x.sector.astype(int).values].values
        obs=maxR(th,t,e,f0,bs,rs)
        vals=[]
        for ip in range(Nperm):
            ep=rng.permutation(e); br=maxR(th,t,ep,f0,bs,rs); vals.append(br)
        vals=np.array(vals)
        print("TIC",tic,"f",f0,"observed coarse max R",round(obs[0],4),"r",round(obs[2],3),
              "shuffle maxR 50/90/95/99%",np.round(np.percentile(vals[:,0],[50,90,95,99]),3),
              "shuffle max",round(float(vals[:,0].max()),4),
              "N >= obs",int(np.sum(vals[:,0]>=obs[0])),flush=True)
        for ip,v in enumerate(vals):
            rows.append(dict(tic=tic,f=f0,perm=ip,R=v[0],b=v[1],r=v[2],observed_R=obs[0]))
        np.savez(OUT/f"shuffle_{tic}_{f0:.4f}.npz",vals=vals,observed=np.array(obs))
    pd.DataFrame(rows).to_csv(OUT/"shuffle_summary.csv",index=False)

if __name__=="__main__":
    main()
