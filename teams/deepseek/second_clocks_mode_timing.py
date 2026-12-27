"""Search all coherent pulsation modes in full light curves after removing
the periodic orbital/eclipse signal with an 80/100-harmonic Fourier model,
then test each mode's per-sector phase delay against eclipse timing."""
from __future__ import annotations
import pathlib, pickle
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.timeseries import LombScargle
from scipy.optimize import minimize_scalar

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"second_clocks"
OUT=TEAM/"second_clock_results"
CFG={255921197:dict(P=1.7785206,K=80),202490797:dict(P=1.696279,K=100)}

def build_resid():
    allsec={}
    for tic,cfg in CFG.items():
        m=pd.read_csv(CACHE/f"lc_files_{tic}.csv"); P=cfg["P"]; K=cfg["K"]; secs=[]
        for _,r in m.sort_values("sector").iterrows():
            with fits.open(r.path) as h:
                d=h[1].data; q=np.asarray(d["QUALITY"]); t=np.asarray(d["TIME"],float)
                fl=np.asarray(d["PDCSAP_FLUX"],float)
                g=(q==0)&np.isfinite(t)&np.isfinite(fl)&(fl>0)
                t=t[g]; y=fl[g]/np.median(fl[g])-1
            x=(t-t.mean())/np.ptp(t); cols=[np.ones(len(t)),x,x*x,x**3]
            for k in range(1,K+1): cols += [np.cos(2*np.pi*k*t/P),np.sin(2*np.pi*k*t/P)]
            X=np.column_stack(cols); res=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
            secs.append(dict(sector=int(r.sector),t=t,res=res))
        allsec[tic]=secs
    with open(OUT/"puls_orbital_residuals.pkl","wb") as h: pickle.dump(allsec,h)
    return allsec

def amp_phase(t,r,f):
    C=np.cos(2*np.pi*f*t); S=np.sin(2*np.pi*f*t)
    cc=C@C; ss=S@S; cs=C@S; rc=C@r; rs=S@r; det=cc*ss-cs*cs
    c=(rc*ss-rs*cs)/det; s=(rs*cc-rc*cs)/det
    return float(np.hypot(c,s)),float(np.arctan2(s,c)),float(c*rc+s*rs)

def main():
    allsec=build_resid()
    for tic,cfg in CFG.items():
        secs=allsec[tic]
        freqs=np.arange(2.0,60.0,0.004); psum=np.zeros(len(freqs))
        for s in secs:
            psum+=LombScargle(s["t"],s["res"],fit_mean=False,center_data=False).power(freqs,method="fast")
        # local maxima
        lmax=[i for i in range(1,len(freqs)-1) if psum[i]>psum[i-1] and psum[i]>=psum[i+1]]
        lmax=sorted(lmax,key=lambda i:-psum[i])
        chosen=[]
        for i in lmax:
            if all(abs(freqs[i]-freqs[j])>.09 for j in chosen): chosen.append(i)
            if len(chosen)>=18: break
        rows=[]
        for ii in chosen:
            f0=float(freqs[ii])
            # small local refinement using all-sector projection power
            def total(f):
                return sum(amp_phase(s["t"],s["res"],f)[2] for s in secs)
            opt=minimize_scalar(lambda f:-total(f),bounds=(f0-.006,f0+.006),method="bounded",options={"xatol":1e-8})
            f=float(opt.x); pp=-float(opt.fun)
            t=np.array([np.median(s["t"]) for s in secs]); th=np.array([amp_phase(s["t"],s["res"],f)[1] for s in secs])
            amp=np.array([amp_phase(s["t"],s["res"],f)[0] for s in secs])
            dtheta=(th-th[0]+np.pi)%(2*np.pi)-np.pi
            k=np.rint(-f*(t-t[0])-dtheta/(2*np.pi)).astype(int)
            Phi=th[0]+dtheta+2*np.pi*k
            co=np.polyfit(t,Phi,1); fb=-co[0]/(2*np.pi); phase_res=Phi-np.polyval(co,t)
            delay=phase_res/(2*np.pi*fb)*86400.0
            rows.append(dict(tic=tic,f=f,power=pp,amp_mean=float(amp.mean()),amp_std=float(amp.std()),
                             fbest=fb,delay_std=float(delay.std()),
                             sector=",".join(str(s["sector"]) for s in secs),
                             delay=",".join(f"{v:.4f}" for v in delay),
                             amps=",".join(f"{v:.7f}" for v in amp)))
            print(tic,f"f={f:.6f} power={pp:.3f} amp={amp.mean():.6f} delaystd={delay.std():.1f}s",flush=True)
        pd.DataFrame(rows).to_csv(OUT/f"mode_grid_timing_{tic}.csv",index=False)
        np.savez(OUT/f"mode_grid_spectrum_{tic}.npz",freqs=freqs,psum=psum)

if __name__=="__main__":
    main()
