"""Extract pulsation phases from full TESS light curves with orbital eclipse harmonics
fitted simultaneously (avoids the periodic eclipse-mask window aliases)."""
from __future__ import annotations
import pathlib, json
import numpy as np
import pandas as pd
from astropy.io import fits

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"second_clocks"
OUT=TEAM/"second_clock_results"
# frequencies from the independent masked-LS refinement; they will be refined again
FREQS={
 255921197:{"P":1.7785206,"K":80,"modes":[18.730354761]},
 202490797:{"P":1.696279,"K":100,"modes":[6.348185713,5.114629294,3.944356597,19.819000474,6.070692191]},
}

def main():
    rows=[]
    for tic,cfg in FREQS.items():
        P=cfg["P"]; K=cfg["K"]; modes=cfg["modes"]
        m=pd.read_csv(CACHE/f"lc_files_{tic}.csv")
        for _,rr in m.sort_values("sector").iterrows():
            with fits.open(rr.path) as h:
                d=h[1].data; q=np.asarray(d["QUALITY"]); t=np.asarray(d["TIME"],float)
                fl=np.asarray(d["PDCSAP_FLUX"],float)
                g=(q==0)&np.isfinite(t)&np.isfinite(fl)&(fl>0)
                t=t[g]; y=fl[g]/np.median(fl[g])-1
            x=(t-t.mean())/np.ptp(t); cols=[np.ones(len(t)),x,x*x,x**3]
            for k in range(1,K+1): cols += [np.cos(2*np.pi*k*t/P),np.sin(2*np.pi*k*t/P)]
            for f in modes: cols += [np.cos(2*np.pi*f*t),np.sin(2*np.pi*f*t)]
            X=np.column_stack(cols); co=np.linalg.lstsq(X,y,rcond=None)[0]; res=y-X@co
            for j,f in enumerate(modes):
                c,qv=co[-2*len(modes)+2*j:-2*len(modes)+2*j+2] if j<len(modes)-1 else co[-2:]
                # safer indexing
                base=len(co)-2*len(modes)
                c=co[base+2*j]; qv=co[base+2*j+1]
                rows.append(dict(tic=tic,grid_f=f,sector=int(rr.sector),tmid=float(np.median(t)),
                                 amp=float(np.hypot(c,qv)),theta=float(np.arctan2(qv,c)),
                                 n=int(len(t)),resid_rms=float(res.std()),raw_rms=float(y.std())))
            print(tic,int(rr.sector),"resid",round(float(res.std()),5),"raw",round(float(y.std()),5),flush=True)
    pd.DataFrame(rows).to_csv(OUT/"puls_full_raw.csv",index=False)

if __name__=="__main__":
    main()
