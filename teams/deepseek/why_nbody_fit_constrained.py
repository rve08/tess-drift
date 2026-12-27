"""N-body fit with the third-star mass held in Gaia's quoted m2 interval [0.495,0.676]."""
import sys,json,time
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
TEAM=Path(__file__).resolve().parent; sys.path.insert(0,str(TEAM))
import why_nbody_fit as nf, why_nbody_rates as nr
base=json.loads((TEAM/'nbody_fit_nominal.json').read_text())['x']; p0=np.array(base,float); p0[5]=max(p0[5],.495)
lo=np.array([0.,0.,65.,40.,-120.,.495,3.20]); hi=np.array([360.,.75,110.,110.,170.,.676,3.80])
print('start',p0,nf.residuals(p0,False,True),flush=True)
t0=time.time(); r=least_squares(nf.residuals,p0,args=(False,),bounds=(lo,hi),x_scale=[10,.1,5,5,20,.04,.05],max_nfev=60,verbose=2,ftol=1e-7,xtol=1e-7,gtol=1e-7)
print('done',time.time()-t0,r.nfev,r.cost,r.message,flush=True); print('x',r.x.tolist()); print('res',r.fun); nf.residuals(r.x,False,True)
d=dict(x=r.x.tolist(),cost=float(r.cost),nfev=int(r.nfev),residuals=r.fun.tolist())
om,inc,rt=nr.model_rates(*r.x[:6],m12=r.x[6],flip=False,nsamp=65); d.update(omega_dot=om,inc_dot=inc)
(TEAM/'nbody_fit_constrained.json').write_text(json.dumps(d,indent=2))
