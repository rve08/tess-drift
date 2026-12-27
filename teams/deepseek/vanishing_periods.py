"""Refine the two TESS periods per target with a global two-waveform Fourier fit."""
from __future__ import annotations
import pathlib, json
import numpy as np
import pandas as pd
from astropy.io import fits

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"vanishing"; OUT=TEAM/"vanishing_results"; OUT.mkdir(exist_ok=True)
P0={125787704:(6.5594,7.6915),412074304:(7.3424,6.7207),370440624:(2.2349,8.7052),
    414026507:(4.2295,6.4555),59453672:(7.5125,8.3576)}
KV={125787704:20,412074304:25,370440624:20,414026507:20,59453672:12}

def load(tic):
    m=pd.read_csv(CACHE/"qlp_files.csv"); T=[];Y=[]; secs=[]
    for _,r in m[m.tic==tic].sort_values("sector").iterrows():
        with fits.open(r.path) as h:
            dd=h[1].data; names=dd.names; q=np.asarray(dd["QUALITY"]).astype(np.int64)
            t=np.asarray(dd["TIME"],float)
            fc="KSPSAP_FLUX" if "KSPSAP_FLUX" in names and np.isfinite(np.asarray(dd["KSPSAP_FLUX"],float)).sum()>100 else "DET_FLUX"
            fl=np.asarray(dd[fc],float); g=(q==0)&np.isfinite(t)&np.isfinite(fl)&(fl>0)
            t=t[g]; y=fl[g]/np.median(fl[g])-1
        bi=np.floor((t-t.min())/(15/1440)).astype(int)
        tt=np.array([t[bi==b].mean() for b in np.unique(bi)]); yy=np.array([y[bi==b].mean() for b in np.unique(bi)])
        T.append(tt);Y.append(yy);secs.append(int(r.sector))
    return np.concatenate(T),np.concatenate(Y),secs

def rms_for(t,y,PA,PB,K):
    cols=[]
    for P in (PA,PB):
        for k in range(1,K+1): cols += [np.cos(2*np.pi*k*t/P),np.sin(2*np.pi*k*t/P)]
    X=np.column_stack(cols); c=np.linalg.lstsq(X,y,rcond=None)[0]; r=y-X@c
    return float(np.sqrt(np.mean(r*r)))

def main():
    out={}
    for tic in P0:
        t,y,secs=load(tic); PA,PB=P0[tic]; K=KV[tic]
        for it in range(2):
            va=np.linspace(PA-.0018,PA+.0018,181)
            rmsa=[rms_for(t,y,v,PB,K) for v in va]; PA=float(va[int(np.argmin(rmsa))])
            vb=np.linspace(PB-.0018,PB+.0018,181)
            rmsb=[rms_for(t,y,PA,v,K) for v in vb]; PB=float(vb[int(np.argmin(rmsb))])
            print(tic,"iter",it,"PA",PA,"PB",PB,"rms",min(rmsb),flush=True)
        out[str(tic)]=[PA,PB,K]
        np.savez(OUT/f"period_scan_{tic}.npz",va=va,rmsa=rmsa,vb=vb,rmsb=rmsb)
    json.dump(out,open(OUT/"periods.json","w"),indent=2)

if __name__=="__main__": main()
