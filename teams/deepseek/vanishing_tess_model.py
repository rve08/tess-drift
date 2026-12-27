"""Global two-template TESS model: extract both pair waveforms and per-sector amplitude."""
from __future__ import annotations
import pathlib, json
import numpy as np
import pandas as pd
from astropy.io import fits

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"vanishing"; OUT=TEAM/"vanishing_results"

def load(tic):
    m=pd.read_csv(CACHE/"qlp_files.csv"); secs=[]
    for _,r in m[m.tic==tic].sort_values("sector").iterrows():
        with fits.open(r.path) as h:
            dd=h[1].data; names=dd.names; q=np.asarray(dd["QUALITY"]).astype(np.int64)
            t=np.asarray(dd["TIME"],float)
            fc="KSPSAP_FLUX" if "KSPSAP_FLUX" in names and np.isfinite(np.asarray(dd["KSPSAP_FLUX"],float)).sum()>100 else "DET_FLUX"
            fl=np.asarray(dd[fc],float); g=(q==0)&np.isfinite(t)&np.isfinite(fl)&(fl>0)
            t=t[g]; y=fl[g]/np.median(fl[g])-1
        # 10-minute mean bins
        bi=np.floor((t-t.min())/(10/1440)).astype(int)
        tt=np.array([t[bi==b].mean() for b in np.unique(bi)])
        yy=np.array([y[bi==b].mean() for b in np.unique(bi)])
        secs.append(dict(sector=int(r.sector),t=tt,y=yy))
    return secs

def design_base(t,secs):
    # sector intercept and linear trend (centered per sector)
    cols=[]
    for s in secs:
        m=np.isin(t,s["t"]); xx=(t-s["t"].mean())/np.ptp(s["t"])
        cols.append(m.astype(float)); cols.append(np.where(m,xx,0.0))
    return np.column_stack(cols)

def main():
    periods=json.load(open(OUT/"periods.json")); rows=[]; tmpl={}
    for ticstr,val in periods.items():
        tic=int(ticstr); PA,PB,K=val; K=32 if tic==59453672 else 40
        secs=load(tic); t=np.concatenate([s["t"] for s in secs]); y=np.concatenate([s["y"] for s in secs])
        B=design_base(t,secs); cols=[B]
        basis={}
        for name,P in [("A",PA),("B",PB)]:
            arr=[]
            for k in range(1,K+1):
                cc=np.cos(2*np.pi*k*t/P); ss=np.sin(2*np.pi*k*t/P)
                arr += [cc,ss]
            basis[name]=np.column_stack(arr); cols.append(basis[name])
        X=np.column_stack(cols); co=np.linalg.lstsq(X,y,rcond=None)[0]; res=y-X@co
        print("\nTIC",tic,"PA",PA,"PB",PB,"K",K,"N",len(t),"rms",round(float(res.std()),5),"raw",round(float(y.std()),5),flush=True)
        nbase=B.shape[1]; idx={}; pos=nbase
        for name,P in [("A",PA),("B",PB)]: idx[name]=(pos,pos+2*K); pos+=2*K
        N=4000; ph=np.arange(N)/N; waves={}
        for name,P in [("A",PA),("B",PB)]:
            a,b=idx[name]; coef=co[a:b]; cc=coef[0::2]; ss=coef[1::2]; arr=np.zeros(N)
            for k in range(1,K+1): arr += cc[k-1]*np.cos(2*np.pi*k*ph)+ss[k-1]*np.sin(2*np.pi*k*ph)
            waves[name]=arr
            # minima with depth > 5% of max depth or absolute .004
            mins=[]
            for j in range(N):
                if arr[j]<=arr[(j-1)%N] and arr[j]<arr[(j+1)%N] and arr[j]<-.003: mins.append((j/N,arr[j]))
            print(" ",name,"minima",[(round(float(a),4),round(float(d),4)) for a,d in mins],flush=True)
            tmpl[f"{tic}_{name}_wave"]=arr; tmpl[f"{tic}_{name}_phase"]=ph
        # per-sector fit with fixed global waveforms (simultaneous A and B)
        for s in secs:
            ts=s["t"]; ys=s["y"]; xx=(ts-ts.mean())/np.ptp(ts)
            base=np.column_stack([np.ones(len(ts)),xx])
            FA=np.interp((ts/PA)%1,ph,waves["A"],period=1.0); FB=np.interp((ts/PB)%1,ph,waves["B"],period=1.0)
            XS=np.column_stack([base,FA,FB]); cf=np.linalg.lstsq(XS,ys,rcond=None)[0]; rr=ys-XS@cf
            cov=np.var(rr,ddof=XS.shape[1])*np.linalg.inv(XS.T@XS); se=np.sqrt(np.diag(cov))
            sminA=float(waves["A"].min()); sminB=float(waves["B"].min())
            rows.append(dict(tic=tic,sector=s["sector"],scaleA=float(cf[2]),errA=float(se[2]),scaleB=float(cf[3]),errB=float(se[3]),
                             depthA=float(-cf[2]*sminA),depthA_err=float(se[2]*abs(sminA)),
                             depthB=float(-cf[3]*sminB),depthB_err=float(se[3]*abs(sminB)),
                             rms=float(rr.std()),tmid=float(np.median(ts)),n=len(ts)))
            print("  sec",s["sector"],"sA",round(float(cf[2]),3),"depthA",round(float(-cf[2]*sminA),4),"+-",round(float(se[2]*abs(sminA)),4),
                  "sB",round(float(cf[3]),3),"depthB",round(float(-cf[3]*sminB),4),"+-",round(float(se[3]*abs(sminB)),4),flush=True)
    pd.DataFrame(rows).to_csv(OUT/"tess_depths.csv",index=False)
    np.savez_compressed(OUT/"tess_templates.npz",**tmpl)

if __name__=="__main__": main()
