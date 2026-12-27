"""66-ds2-a: independent TESS sector-19 and sector-59 fast-wave phases."""
from __future__ import annotations
import json, pathlib, sys
import numpy as np, pandas as pd
from scipy.optimize import least_squares
TEAM=pathlib.Path(__file__).resolve().parent; ROOT=TEAM.parents[1]; sys.path.insert(0,str(TEAM))
OUT=TEAM/'cache'/'contact_weight'
import cw_fit_pair as fp
P=0.2580464920965426
nz=np.load(OUT/'cw_best_shape.npz'); S=nz['S']; PH=nz['ph']; c=np.fft.rfft(S[:-1])/len(S[:-1]); c=c[:15]
def evalc(phi):
    out=np.real(c[0])*np.ones_like(phi)
    for k in range(1,len(c)): out+=2*np.real(c[k]*np.exp(2j*np.pi*k*phi))
    return out
data=fp.load()
recs=[]
for s,t,y in data:
    tau=(t-t.mean())/10.
    def solve(par,full=False):
        beta,dt=par
        phi=np.mod((t-(1819.2339024109272+dt))/P,1.)
        Sh=evalc(phi)
        st=1+beta*(Sh-1)
        X=np.column_stack([st,tau,tau**2,tau**3])
        co=np.linalg.lstsq(X,y,rcond=None)[0]
        r=y-X@co
        if full: return r,co
        return r
    res=least_squares(solve,[.243,0.],x_scale=[.05,1e-5],diff_step=1e-4,xtol=1e-11,ftol=1e-11,gtol=1e-11,max_nfev=150)
    beta,dt=res.x; r,co=solve(res.x,True); n=len(t); resid_rms=np.std(r); s2=np.sum(r*r)/(n-5)
    cov=np.linalg.pinv(res.jac.T@res.jac)*s2
    rec=dict(sector=s,beta=float(beta),dt_seconds=float(dt*86400),dt_err_seconds=float(np.sqrt(max(cov[1,1],0))*86400),
             rms_counts=float(resid_rms),n=int(n),C=float(co[0]),linear=co.tolist(),dt_from_tconj_btjd=1819.2339024109272+float(dt))
    recs.append(rec); print(rec,flush=True)
# relative phase between the two sectors: delta observed vs P fixed
r19,r59=recs
diff=r59['dt_seconds']-r19['dt_seconds']; err=np.hypot(r19['dt_err_seconds'],r59['dt_err_seconds'])
print('sector59-minus-19 timing residual sec %.3f +- %.3f'%(diff,err),flush=True)
(OUT/'cw_tess_clock.json').write_text(json.dumps({'fits':recs,'diff59_minus_19_seconds':diff,'diff_err_seconds':float(err)},indent=2),encoding='utf-8')
