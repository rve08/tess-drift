"""Independent historic checks: Gaia DR4 epoch photometry and ASAS-SN Sky Patrol.

Uses the linear ephemeris fitted to the TESS primary centres; depth shape
(FWHM h=0.0281 d, exponent n=2.70) is the TESS profile, scaled freely.
"""
from __future__ import annotations
import pathlib
import math
import numpy as np
import pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"cross_377278259"
T0=0.4515696857363156
P=2.5221239474342623
H=0.0281
NEXP=2.70

def shape(dt):
    z=np.abs(dt)/H
    return np.exp(-np.log(2)*z**NEXP)

def wls(X,y,sig):
    A=X/sig[:,None]; b=y/sig
    coef,res,rank,sv=np.linalg.lstsq(A,b,rcond=None)
    r=y-X@coef; chi2=float(np.sum((r/sig)**2)); dof=len(y)-X.shape[1]
    cov=np.linalg.inv((X/sig[:,None]).T@(X/sig[:,None]))
    return coef,np.sqrt(np.diag(cov)),chi2,dof,r

def fit_band(t,flux,ferr,T0,P,degree=1,shift=0.0,clip=True):
    # remove points with nonfinite/nonpositive
    good=np.isfinite(t)&np.isfinite(flux)&np.isfinite(ferr)&(flux>0)&(ferr>0)
    t=t[good]; flux=flux[good]; ferr=ferr[good]
    med=np.median(flux)
    flux=flux/med; ferr=ferr/med
    # scale time
    x=(t-np.mean(t))/max(np.ptp(t),1)
    dt=(((t-T0+shift)/P+0.5)%1-0.5)*P
    S=shape(dt)
    cols=[np.ones(len(t))]+[x**k for k in range(1,degree+1)]+[-S]
    X=np.column_stack(cols)
    keep=np.ones(len(t),bool)
    sig=np.nan
    for _ in range(4):
        coef,se,chi2,dof,r=wls(X[keep],flux[keep],ferr[keep])
        sig=1.4826*np.median(np.abs(r-np.median(r)))
        if not clip or sig<=0: break
        resid_full=np.full(len(t),np.nan)
        resid_full[keep]=r
        new=keep.copy()
        new[keep]=(np.abs(r-np.median(r))<=5*sig)
        if new.sum()<len(coef)+5 or np.array_equal(new,keep): break
        keep=new
    frac=1-np.exp(-np.log(2)*(0.0281/H)**0) if False else None
    # D is the fractional depth; scale the formal error by sqrt(red chi2)
    D=float(coef[-1]); Dse=float(se[-1])*math.sqrt(max(1.0,chi2/dof))
    return dict(N=int(keep.sum()),D=D,D_se=Dse,
                chi2red=chi2/dof,sig_mad=float(sig),degree=degree,shift=shift,
                tmin=float(t.min()),tmax=float(t.max()))

def main():
    print("TESS ephem T0",T0,"P",P)
    # Gaia epoch photometry
    g=pd.read_csv(CACHE/"asassn_gaia.csv",comment="#")
    g["bt"]=g.bjd_tdb_g-2457000.0
    print("\nGAIA DR4 epoch photometry (G, BP, RP)")
    for band,timecol,magcol,fluxcol,errc,tcol in [
        ("G","bjd_tdb_g","g_mag","g_flux","g_flux_err","q_g"),
        ("BP","bjd_tdb_bp","bp_mag","bp_flux","bp_flux_err","q_bp"),
        ("RP","bjd_tdb_rp","rp_mag","rp_flux","rp_flux_err","q_rp")]:
        d=g[np.isfinite(g[timecol])].copy()
        for qval in [0,None]:
            dd=d if qval is None else d[(d[tcol]==qval)]
            if len(dd)<8: continue
            # g_flux corresponds to g time; bp/rp flux to their own time cols
            bt=dd[timecol].to_numpy()-2457000
            res=fit_band(bt,dd[fluxcol].to_numpy(float),dd[errc].to_numpy(float),T0,P,degree=1)
            print(band,"quality" if qval is not None else "all",qval,res)
        # directly inspect points within |phase|<.02 for G
        if band=="G":
            ph=((d.bjd_tdb_g.to_numpy()-2457000-T0)/P+.5)%1-.5
            sel=np.abs(ph)<.025
            print("G points |phase|<.025:")
            print(pd.DataFrame(dict(bt=d.bjd_tdb_g.to_numpy()[sel]-2457000,
                    gmag=d.g_mag.to_numpy()[sel],err=d.g_mag_err.to_numpy()[sel],
                    q=d.q_g.to_numpy()[sel],phase=ph[sel])).to_string(index=False))
    # ASAS-SN
    lines=open(CACHE/"asassn_lc.csv",encoding="utf8").read().splitlines()
    hidx=next(i for i,l in enumerate(lines) if not l.startswith("#"))
    a=pd.read_csv(CACHE/"asassn_lc.csv",skiprows=hidx,comment="#")
    a["bt"]=a.bjd-2457000.0
    print("\nASAS-SN")
    for band in ["V","g"]:
        d=a[(a.band==band)&(a.quality==0)&(a.detected==1)].copy()
        t=d.bt.to_numpy(float); fl=d.flux.to_numpy(float); fe=d.flux_err.to_numpy(float)
        print("\nband",band,"all q0 n",len(d),"BTJD",t.min(),t.max(),
              "flux med",np.median(fl),"err med",np.median(fe))
        # scan constant phase/time offset around TESS linear prediction
        best=None
        for sh in np.linspace(-0.08,0.08,801):
            r=fit_band(t,fl,fe,T0,P,degree=2,shift=sh)
            z=r["D"]/r["D_se"]
            if best is None or z>best[0]: best=(z,sh,r)
        print("  best offset shift d",round(best[1],4),"z",round(best[0],2),best[2])
        # fixed TESS alignment
        r=fit_band(t,fl,fe,T0,P,degree=2,shift=0.0)
        print("  fixed TESS phase",r)
        # fit time chunks using best offset (or zero)
        sh=best[1]
        edges=np.linspace(t.min(),t.max(),5) if band=="g" else np.linspace(t.min(),t.max(),3)
        for lo,hi in zip(edges[:-1],edges[1:]):
            m=(t>=lo)&(t<=hi)
            if m.sum()<50: continue
            rr=fit_band(t[m],fl[m],fe[m],T0,P,degree=1 if band=="g" else 0,shift=sh)
            print(f"   chunk {lo:.0f}-{hi:.0f} (n={m.sum()}): D={rr['D']:.4f}+-{rr['D_se']:.4f} z={rr['D']/rr['D_se']:.1f}")

if __name__=="__main__":
    main()
