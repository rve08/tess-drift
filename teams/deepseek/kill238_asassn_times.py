"""ASAS-SN-only eclipse timing blocks for TIC 238878215 using the TESS waveform as a shape template."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"kill_238878215"; OUT=TEAM/"kill_238878215_results"
T=np.load(OUT/"tess_waveforms.npz")["67"]
P0=1/2.846718
BLOCKS={"G1":(1080,2215),"G2":(2215,2945),"G3":(2945,3676),"G4":(3676,4400),
        "V1":(-300,700),"V2":(700,1500)}

def tval(phase,arr):
    N=len(arr); x=(phase%1.0)*N; i0=np.floor(x).astype(int)%N; f=x-np.floor(x)
    return arr[i0]*(1-f)+arr[(i0+1)%N]*f

def fit_shift(t,y,sig,arr,delta):
    ph=(t/P0)%1.0
    # derivative of template wrt phase shift (radians in phase cycles); numerical
    h=1e-4; dv=(tval(ph-delta+h,arr)-tval(ph-delta-h,arr))/(2*h)
    xx=(t-t.mean())/max(np.ptp(t),1.0)
    base=[np.ones(len(t)),xx,xx*xx]
    tv=tval(ph-delta,arr)
    X=np.column_stack(base+[tv,dv]) # dv column for linearized delta correction
    w=1/sig
    co=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0]
    rr=(y-X@co)*w
    return float(rr@rr),co

def main():
    p=CACHE/"asassn.csv"; lines=open(p,encoding="utf8").read().splitlines()
    hi=next(i for i,l in enumerate(lines) if not l.startswith("#"))
    d=pd.read_csv(p,skiprows=hi,comment="#"); d["btjd"]=d.bjd-2457000
    d=d[(d.quality==0)&(d.detected==True)&np.isfinite(d.mag)&(d.mag>0)&
        np.isfinite(d.mag_err)&(d.mag_err>0)].copy()
    rows=[]
    for band in ["g","V"]:
        db=d[d.band==band]; med=np.median(db.mag.values)
        for nm,(lo,hi) in BLOCKS.items():
            if not ((band=="g" and nm.startswith("G")) or (band=="V" and nm.startswith("V"))): continue
            z=db[(db.btjd>=lo)&(db.btjd<hi)].copy()
            if len(z)<30: continue
            t=z.btjd.values.astype(float); y=10**(-0.4*(z.mag.values-med))-1.0
            sig=0.921034*z.mag_err.values
            # scan delta; note T is the TESS waveform with its own mean/scale; fit amplitude free
            grid=np.linspace(-.25,.25,501); vals=[]
            for delta in grid:
                chi,co=fit_shift(t,y,sig,T,delta); vals.append(chi)
            j=int(np.argmin(vals)); delta=float(grid[j])
            # refine and allow linearized delta adjustment from dv coefficient
            fine=np.linspace(delta-.002,delta+.002,201); vv=[]
            for dd in fine:
                chi,co=fit_shift(t,y,sig,T,dd); vv.append(chi)
            jj=int(np.argmin(vv)); delta=float(fine[jj]); chi,co=fit_shift(t,y,sig,T,delta)
            A=float(co[3]); 
            # Jacobian covariance wrt delta: recompute with actual derivative column
            ph=(t/P0)%1; h=1e-4; dv=(tval(ph-delta+h,T)-tval(ph-delta-h,T))/(2*h)
            xx=(t-t.mean())/max(np.ptp(t),1.0); tv=tval(ph-delta,T)
            X=np.column_stack([np.ones(len(t)),xx,xx*xx,tv,-A*dv])
            wgt=1/sig; sol=np.linalg.lstsq(X*wgt[:,None],y*wgt,rcond=None)[0]
            r=(y-X@sol)*wgt; dof=max(1,len(t)-X.shape[1]); s2=float(r@r/dof)
            cov=s2*np.linalg.inv((X*wgt[:,None]).T@(X*wgt[:,None])); se=np.sqrt(np.diag(cov))
            delta += float(sol[4]); # linearized correction
            oc=delta*P0*86400.0
            rows.append(dict(band=band,block=nm,tmid=float(np.median(t)),btjd_min=float(t.min()),btjd_max=float(t.max()),
                             N=int(len(t)), delta=float(delta), delta_se=float(se[4]), oc_s=float(oc),
                             oc_err_s=float(se[4]*P0*86400), amp=float(A), resid=float(np.std(r)),chi_red=float(s2)))
            print(band,nm,"N",len(t),"delta",round(delta,5),"+/-",round(float(se[4]),5),
                  "OC_s",round(oc,1),"+/-",round(float(se[4]*P0*86400),1),"amp",round(A,3),"rms",round(float(np.std(r)),3),flush=True)
    pd.DataFrame(rows).to_csv(OUT/"asassn_oc_blocks.csv",index=False)

if __name__=="__main__": main()
