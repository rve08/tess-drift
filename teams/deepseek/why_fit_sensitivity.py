"""Systematics: repeat the full physical fit with limb-darkening u=0.3 or 0.7,
and with the anomalistic period fixed at Gaia's SB1 value."""
from __future__ import annotations
import sys,json,time
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
TEAM=Path(__file__).resolve().parent; sys.path.insert(0,str(TEAM))
import why_fit_physical as ff
X0=np.load(TEAM/'fit_tess_physical_x.npy')
N=24361

def run_case(name,u=0.5,fixP=None,max_nfev=22):
    rows=ff.load_tess_sap(); ff.U_LD=u
    xstart=X0.copy()
    free=np.arange(len(xstart))
    lo=list([9.039,0.03,80,-20,0.000,-0.3,0.03,0.005,0.05,X0[9]-0.5,0.2])
    hi=list([9.042,0.30,170,20,0.5,0.3,0.30,0.20,1.0,X0[9]+0.5,1.0])
    for _ in range(4): lo += [0.90,-1e-2,-1e-3]; hi += [1.10,1e-2,1e-3]
    lo=np.array(lo); hi=np.array(hi)
    if fixP is not None:
        xstart[0]=fixP; free=np.delete(free,0)
    def expand(z):
        x=xstart.copy(); x[free]=z; return x
    def fun(z): return ff.residuals(expand(z),rows)
    t0=time.time()
    out=least_squares(fun,xstart[free],bounds=(lo[free],hi[free]),x_scale='jac',max_nfev=max_nfev,
                      ftol=1e-9,xtol=1e-9,gtol=1e-9,verbose=2)
    x=expand(out.x); chi2=float(np.sum(out.fun**2)); n=len(out.fun); k=len(out.x)
    d=dict(name=name,u=u,fixP=fixP,chi2=chi2,N=n,k_free=k,BIC=chi2+k*np.log(n),seconds=time.time()-t0,nfev=int(out.nfev),x=x.tolist())
    (TEAM/f'fit_sensitivity_{name}.json').write_text(json.dumps(d,indent=2))
    names=['P','e','omega','omdot','cosi','cdot','R1a','R2a','J','Mref','alpha']
    print('\n==',name,'chi2',chi2,'k',k,'BIC',d['BIC'],'nfev',out.nfev,'sec',d['seconds'],flush=True)
    for j,nm in enumerate(names): print(nm,x[j],flush=True)
    return d

if __name__=='__main__':
    run_case('u03',u=0.3)
    run_case('u07',u=0.7)
    run_case('Pgaia',u=0.5,fixP=9.040291877202534)
