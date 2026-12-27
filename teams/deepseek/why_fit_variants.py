"""Nested physical-geometry fits: full (omega and tilt vary), turning-only
(omega varies, i fixed), tipping-only (i varies, omega fixed), static."""
from __future__ import annotations
import sys, json, time
from pathlib import Path
import numpy as np
TEAM=Path(__file__).resolve().parent
sys.path.insert(0,str(TEAM))
import why_fit_physical as ff

N=24361
# full-solution vector saved earlier
X0=np.load(TEAM/'fit_tess_physical_x.npy')
LO=list([9.039,0.03,80,-20,0.000,-0.3,0.03,0.005,0.05,X0[9]-0.5,0.2])
HI=list([9.042,0.30,170,20,0.5,0.3,0.30,0.20,1.0,X0[9]+0.5,1.0])
for _ in range(4): LO += [0.90,-1e-2,-1e-3]; HI += [1.10,1e-2,1e-3]
LO=np.array(LO); HI=np.array(HI)

def fit_variant(name, fix_omdot, fix_cdot):
    rows=ff.load_tess_sap()
    xstart=X0.copy()
    # sensible starts for the restricted models
    if fix_omdot: xstart[2]=130.5; xstart[3]=0.0
    if fix_cdot: xstart[4]=0.06; xstart[5]=0.0
    if fix_omdot and fix_cdot: xstart[0]=9.04079
    fixed={}
    if fix_omdot: fixed[3]=xstart[3]
    if fix_cdot: fixed[5]=xstart[5]
    free=np.array([i for i in range(len(xstart)) if i not in fixed],int)
    def expand(z):
        x=xstart.copy(); x[free]=z; return x
    def fun(z): return ff.residuals(expand(z),rows)
    lo=LO[free]; hi=HI[free]; z0=xstart[free]
    # starting value for a fixed parameter must satisfy bounds; free only checked
    t0=time.time()
    res=__import__('scipy.optimize',fromlist=['least_squares']).least_squares(fun,z0,bounds=(lo,hi),x_scale='jac',
               max_nfev=45,verbose=2,ftol=1e-9,xtol=1e-9,gtol=1e-9)
    x=expand(res.x); chi2=float(np.sum(res.fun**2)); k=len(x)
    d=dict(name=name,chi2=chi2,N=N,k=k,dof=N-k,BIC=chi2+k*np.log(N),AIC=chi2+2*k,
           seconds=time.time()-t0,nfev=int(res.nfev),message=str(res.message),x=x.tolist())
    (TEAM/f'fit_variant_{name}.json').write_text(json.dumps(d,indent=2))
    print('\n==',name,'chi2',chi2,'k',k,'BIC',d['BIC'],'nfev',res.nfev,'sec',d['seconds'],flush=True)
    names=['P','e','omega','omdot','cosi','cdot','R1a','R2a','J','Mref','alpha']
    for j,nm in enumerate(names): print(nm,x[j],flush=True)
    return d

if __name__=='__main__':
    out=[]
    out.append(fit_variant('turns_only',False,True))
    out.append(fit_variant('tips_only',True,False))
    out.append(fit_variant('static',True,True))
    (TEAM/'fit_variants_summary.json').write_text(json.dumps(out,indent=2))
