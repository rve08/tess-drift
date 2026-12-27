"""Fit the TESS individual-eclipse timing series for TIC 445629492."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
OUT=TEAM/"tight_triple_results"

def main():
    d=pd.read_csv(OUT/"tess_events.csv")
    d["kind"]=np.where(d.fwhm_h>5.5,"primary","secondary")
    d=d.sort_values("tc").reset_index(drop=True)
    Papprox=7.985
    for kind in ["primary","secondary"]:
        m=d.kind==kind; ix=d.index[m]
        d.loc[ix,"n"]=np.rint((d.loc[ix,"tc"].values-d.loc[ix,"tc"].values[0])/Papprox).astype(int)
    t=d.tc.values; n=d.n.values; isP=(d.kind.values=="primary").astype(float)
    X0=np.column_stack([isP,1-isP,n])
    c0=np.linalg.lstsq(X0,t,rcond=None)[0]; oc0=(t-X0@c0)*86400
    d["linear_oc_s"]=oc0
    def fit(P):
        X=np.column_stack([isP,1-isP,n,np.cos(2*np.pi*t/P),np.sin(2*np.pi*t/P)])
        c=np.linalg.lstsq(X,t,rcond=None)[0]; r=(t-X@c)*86400
        return np.sum(r*r),c,X,r
    grid=np.linspace(60,200,7001);chis=np.array([fit(P)[0] for P in grid]);j=int(np.argmin(chis))
    bestP=float(grid[j]); chi,c,X,r=fit(bestP); rms=np.sqrt(chi/(len(t)-5))
    # residuals may have units seconds; rms in seconds from r already seconds
    print("N",len(t),"Pinner",c[2],"linear RMS_s",np.std(oc0),"linear chi_ss_s2",np.sum(oc0**2))
    print("best Pout",bestP,"amp_s",np.hypot(c[3],c[4])*86400,"rms_s",rms,"resid_ss",chi,"phase",np.arctan2(c[4],c[3]))
    d["linear_model_time"]=X0@c0; d["best_model_time"]=X@c; d["best_resid_s"]=r
    d.to_csv(OUT/"tess_timing_fit.csv",index=False)
    for kind in ["primary","secondary"]:
        m=d.kind==kind
        print(kind,"N",m.sum(),"rms linear O-C s",np.std(d.loc[m,"linear_oc_s"]),"rms after sine s",np.std(d.loc[m,"best_resid_s"]))
    # values at fixed 109 and alternative aliases
    for P in [83.69,108.306,108.32,109,130,153.04]:
        chi,c,X,r=fit(P);print("fixedP",P,"rms_s",np.sqrt(np.mean(r*r)),"amp_s",np.hypot(c[3],c[4])*86400,"dchi_vs_best",np.sum(r*r)-chi)

if __name__=="__main__": main()
