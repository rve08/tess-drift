"""Own TESS search for eclipses of the blended TIC 55746262 field."""
from __future__ import annotations
import pathlib, json
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from scipy.ndimage import median_filter

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"new_pair"
OUT=TEAM/"new_pair_results"; OUT.mkdir(exist_ok=True)

def load_residuals():
    m=pd.read_csv(CACHE/"lc_files.csv")
    sections=[]; ts=[]; ys=[]; raw=[]; secs=[]
    for _,r in m.sort_values("sector").iterrows():
        d=fits.getdata(r.path,1)
        q=np.asarray(d["QUALITY"]); t=np.asarray(d["TIME"],float); f=np.asarray(d["PDCSAP_FLUX"],float)
        good=(q==0)&np.isfinite(t)&np.isfinite(f)&(f>0)
        t=t[good]; f=f[good]; med=np.median(f); f=f/med-1
        dt=np.median(np.diff(t)); win=int(round(0.30/dt))|1
        base=median_filter(f,size=win,mode="nearest"); res=f-base
        sections.append((r.sector,t,res,f))
        # 10-minute bins for BLS
        bi=np.floor((t-t.min())/ (10/1440)).astype(int)
        for b in np.unique(bi):
            mk=bi==b
            if mk.sum()>=2:
                ts.append(t[mk].mean()); ys.append(res[mk].mean()); secs.append(int(r.sector))
    return sections,np.array(ts),np.array(ys),np.array(secs)

if __name__=="__main__":
    sections,t,y,secs=load_residuals()
    print("binned N",len(t),"raw N",sum(len(a[1]) for a in sections))
    pd.DataFrame(dict(t=t,y=y,tic=55746262,sector=secs)).to_csv(OUT/"detrended_binned.csv",index=False)
    T=t.max()-t.min(); fmin=1/15; fmax=1/1.0
    freq=np.arange(fmin,fmax,1/(5*T))
    print("frequencies",len(freq),flush=True)
    model=BoxLeastSquares(t,y,dy=np.full(len(t),0.001/np.sqrt(5)))
    durations=np.array([0.04,0.06,0.08,0.10,0.12,0.15,0.18])
    res=model.power(1/freq,durations,method="fast")
    order=np.argsort(res.power)[::-1]
    shown=[]
    print("TOP BLS peaks")
    for i in order:
        P=1/freq[i]
        if all(abs(P/p-1)>0.02 for p in shown):
            shown.append(P)
            print(f"rank {len(shown):2d}: P={P:.6f} d depth={res.depth[i]:.5f} dur={res.duration[i]:.3f} power={res.power[i]:.3f} depth_snr={res.depth_snr[i]:.1f} loggedP={res.log_likelihood[i]:.1f}",flush=True)
        if len(shown)>=12: break
    # table saved
    pd.DataFrame(dict(period=1/freq,depth=res.depth,duration=res.duration,power=res.power,depth_snr=res.depth_snr)).to_csv(OUT/"bls_power.csv",index=False)
    # finer refine near best peak around 7.6117 and around top rank
    for Pcenter,label in [(1/freq[order[0]],"global_top"),(7.6117,"7.6117")]:
        fine=np.linspace(Pcenter*(1-0.003),Pcenter*(1+0.003),2001)
        rr=model.power(fine,durations)
        j=int(np.argmax(rr.power))
        print(f"REFINED {label}: P={fine[j]:.8f} depth={rr.depth[j]:.6f} dur={rr.duration[j]:.4f} snr={rr.depth_snr[j]:.1f} power={rr.power[j]:.4f}")
        json.dump(dict(label=label,P=float(fine[j]),depth=float(rr.depth[j]),duration=float(rr.duration[j]),snr=float(rr.depth_snr[j]),power=float(rr.power[j])),open(OUT/f"refined_{label}.json","w"),indent=2)
