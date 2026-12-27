"""Per-block ASAS-SN V/g depths for both pairs using TESS-derived phases and templates."""
from __future__ import annotations
import pathlib, json
import numpy as np
import pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"vanishing"; OUT=TEAM/"vanishing_results"
T=np.load(OUT/"tess_templates.npz"); PER=json.load(open(OUT/"periods.json"))
TESS_DEPTH=pd.read_csv(OUT/"tess_depths.csv")
BLOCKS={"G1":(0,2215),"G2":(2215,2945),"G3":(2945,3676),"G4":(3676,6000),
        "V1":(0,730),"V2":(730,1850)}
TICS=[125787704,412074304,370440624,414026507,59453672]

def load(tic):
    p=CACHE/"asassn"/f"{tic}.csv"; lines=open(p,encoding="utf8").read().splitlines()
    hi=next(i for i,l in enumerate(lines) if not l.startswith("#"))
    d=pd.read_csv(p,skiprows=hi,comment="#"); d["btjd"]=d.bjd-2457000
    d=d[(d.quality==0)&(d.detected==True)&np.isfinite(d.mag)&(d.mag>0)&
        np.isfinite(d.mag_err)&(d.mag_err>0)].copy()
    return d

def fit_block(dat,tic,pairA,pairB,PA,PB,sector_scale):
    # dat columns: btjd, mag, mag_err, band, camera, field
    t=dat.btjd.values.astype(float)
    # relative flux in percent-ish ratio units; mean near1
    magref=float(np.median(dat.mag.values)); y=10**(-0.4*(dat.mag.values-magref))-1.0
    # flux error by propagation (small errors)
    sig=0.921034*dat.mag_err.values
    # baseline: per field/camera offset plus smooth time quadratic
    xx=(t-t.mean())/max(np.ptp(t),1.0)
    cols=[np.ones(len(t)),xx,xx*xx]
    # one offset per camera/field; drop one level
    lab=(dat.camera.astype(str)+"|"+dat.field.astype(str)).values
    lev,idx=np.unique(lab,return_inverse=True)
    for j in range(1,len(lev)): cols.append((idx==j).astype(float))
    # templates decrement waveforms; use full waveform (primary + secondary)
    for pair,P in [(pairA,PA),(pairB,PB)]:
        wave=T[f"{tic}_{pair}_wave"]; ph=T[f"{tic}_{pair}_phase"]
        cols.append(np.interp((t/P)%1,np.r_[ph,1.0],np.r_[wave,wave[0]]))
    X=np.column_stack(cols); nbase=X.shape[1]-2
    good=np.ones(len(t),bool)
    for it in range(3):
        Xg=X[good]; yg=y[good]; sg=sig[good]
        Xw=Xg/sg[:,None]; yw=yg/sg
        co=np.linalg.lstsq(Xw,yw,rcond=None)[0]; rr=yg-Xg@co
        # robust sigma from residuals (MAD) and clip at 5 sigma
        rs=1.4826*np.median(np.abs(rr-np.median(rr)))
        new=good.copy(); new[np.where(good)[0][np.abs(rr)>5*max(rs,1e-6)]]=False
        if new.sum()==good.sum(): break
        good=new
    Xg=X[good]; yg=y[good]; sg=sig[good]; co=np.linalg.lstsq(Xg/sg[:,None],yg/sg,rcond=None)[0]
    rr=yg-Xg@co; dof=max(1,len(yg)-Xg.shape[1]); s2=float(np.sum((rr/sg)**2)/dof)
    cov=s2*np.linalg.inv((Xg/sg[:,None]).T@(Xg/sg[:,None]))
    se=np.sqrt(np.diag(cov))
    out={"N":int(len(t)),"Ngood":int(good.sum()),"Nclipped":int((~good).sum()),
         "resid_frac":float(np.std(rr)),"resid_sigma_std":float(s2**0.5)}
    for j,(pair,P) in enumerate([(pairA,PA),(pairB,PB)]):
        c=co[nbase+j]; e=se[nbase+j]; wave=T[f"{tic}_{pair}_wave"]
        dep=-c*float(wave.min()); derr=float(e*abs(wave.min()))
        out[f"scale{pair}"]=float(c); out[f"scale{pair}_err"]=float(e)
        out[f"depth{pair}"]=float(dep); out[f"depth{pair}_err"]=float(derr)
    return out

def main():
    rows=[]
    for tic in TICS:
        PA,PB,_=PER[str(tic)]; d_all=load(tic)
        print("\nTIC",tic,flush=True)
        for band in ["g","V"]:
            d=d_all[d_all.band==band]
            for bname,(lo,hi) in BLOCKS.items():
                if not ((band=="g" and bname.startswith("G")) or (band=="V" and bname.startswith("V"))): continue
                x=d[(d.btjd>=lo)&(d.btjd<hi)]
                if len(x)<30: continue
                r=fit_block(x,tic,"A","B",PA,PB,None); r.update(tic=tic,band=band,block=bname,
                                                               tmin=float(x.btjd.min()),tmax=float(x.btjd.max()),tmid=float(np.median(x.btjd)))
                rows.append(r)
                print(tic,band,bname,"N",r["N"],r["Ngood"],"depthA",f"{r['depthA']:.4f}+-{r['depthA_err']:.4f}",
                      "depthB",f"{r['depthB']:.4f}+-{r['depthB_err']:.4f}","resid%",round(100*r["resid_frac"],2),flush=True)
    pd.DataFrame(rows).to_csv(OUT/"asassn_depths.csv",index=False)

if __name__=="__main__": main()
