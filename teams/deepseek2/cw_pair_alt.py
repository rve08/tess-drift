"""Aperture-robustness fits for 66-ds2-a pair model (r1 and r21 instead of r15)."""
import json, pathlib, sys, time
import numpy as np
from scipy.optimize import least_squares
TEAM=pathlib.Path(__file__).resolve().parent; OUT=TEAM/'cache'/'contact_weight';sys.path.insert(0,str(TEAM))
import cw_fit_pair as fp
th0=np.load(OUT/'cw_pair_best_theta.npy'); out=[]
for col in ('r1','r21'):
    data=fp.load(col)
    lo=[.15,30,0.,.02,-15,fp.T0-.12]; hi=[1.,90.,.6,.8,15,fp.T0+.12]
    res=least_squares(fp.model_resid,th0,args=(data,),bounds=(lo,hi),x_scale='jac',max_nfev=90,xtol=1e-7,ftol=1e-7,diff_step=1e-3)
    r,co,S,c=fp.model_resid(res.x,data,True); q,inc,dmag,beta,dP,tc=res.x
    rec=dict(col=col,q=float(q),incl_deg=float(inc),delta_omega=-float(dmag),beta=float(beta),P=fp.P0+dP*1e-4,tconj=float(tc),rms_counts=float(np.std(r)),rss=float(np.sum(r*r)),S_ptp_pct=float(100*np.ptp(S)),success=bool(res.success),nfev=res.nfev)
    out.append(rec); print(rec,flush=True); (OUT/'cw_pair_alt.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
