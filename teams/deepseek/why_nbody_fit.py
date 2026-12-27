"""Fit the free inner-node angle and outer-orbit nuisance parameters so the
three-body integration reproduces the two measured TESS precession rates.
Observed target uses the full physical fit: omegadot=1.7696+-0.0236 deg/yr;
di/dt=0.6216+-0.0140 deg/yr.  Gaia outer-orbit values enter as Gaussian priors.
"""
from __future__ import annotations
import sys,json,time
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
TEAM=Path(__file__).resolve().parent
sys.path.insert(0,str(TEAM)); import why_nbody_rates as nr
import why_nbody as nb

# Derived i rate from c-dot in the TESS physical solution
c=.03460186905465908; cdot=-.010847406643022169
I_DOT=-cdot/np.sqrt(1-c*c)*180/np.pi
I_DOT_ERR=.00024494071849381205/np.sqrt(1-c*c)*180/np.pi
OM_DOT=1.7696414022124278; OM_ERR=.02364085901765704


def wrap180(x): return (x+180.0)%360.0-180.0

def unpack(p):
    # O, eout, iout, Omout, wout, m3, m12
    return dict(O=p[0],eout=p[1],iout=p[2],Omout=p[3],wout=p[4],m3=p[5],m12=p[6])

def residuals(p,flip=False,verbose=False):
    d=unpack(p)
    try:
        om,inc,rt=nr.model_rates(d['O'],d['eout'],d['iout'],d['Omout'],d['wout'],d['m3'],m12=d['m12'],flip=flip,nsamp=45)
    except Exception:
        return np.ones(8)*1e3
    pr=nr.PRIOR
    r=np.array([
        (om-OM_DOT)/OM_ERR,
        (inc-I_DOT)/I_DOT_ERR,
        (d['eout']-pr['eout'][0])/pr['eout'][1],
        (d['iout']-pr['iout'][0])/pr['iout'][1],
        (d['Omout']-pr['Omout'][0])/pr['Omout'][1],
        wrap180(d['wout']-pr['wout'][0])/pr['wout'][1],
        (d['m3']-pr['m3'][0])/pr['m3'][1],
        (d['m12']-3.50725)/.090,
    ])
    if verbose: print('rates',om,inc,'outer',d['eout'],d['iout'],d['Omout'],d['wout'],d['m3'],'chi2',np.sum(r*r),flush=True)
    return r

def main(flip=False):
    # O, eout, iout, Omout, wout, m3, m12
    p0=np.array([97.5,.25,84.0,75.8,24.8,.53,3.507],float)
    lo=np.array([0.,0.,65.,40.,-120.,.35,3.20])
    hi=np.array([360.,.75,110.,110.,170.,.85,3.80])
    print('initial',p0,'resid',residuals(p0,flip,True),flush=True)
    t0=time.time()
    out=least_squares(residuals,p0,args=(flip,),bounds=(lo,hi),x_scale=[10,0.1,5,5,20,0.04,0.05],
                      max_nfev=80,verbose=2,ftol=1e-7,xtol=1e-7,gtol=1e-7)
    print('DONE sec',time.time()-t0,'nfev',out.nfev,'cost',out.cost,'status',out.status,out.message,flush=True)
    print('params',out.x.tolist(),flush=True); residuals(out.x,flip,True)
    d=dict(flip=bool(flip),x=out.x.tolist(),cost=float(out.cost),nfev=int(out.nfev),residuals=out.fun.tolist(),
           omega_dot=float(nr.model_rates(*out.x[:6],m12=out.x[6],flip=flip,nsamp=65)[0]),
           inc_dot=float(nr.model_rates(*out.x[:6],m12=out.x[6],flip=flip,nsamp=65)[1]),
           target_omega=OM_DOT,target_inc=I_DOT)
    (TEAM/('nbody_fit_flip' if flip else 'nbody_fit_nominal') .replace(' ','_')).with_suffix('.json').write_text(json.dumps(d,indent=2))
    return d

if __name__=='__main__':
    flip='--flip' in sys.argv
    main(flip)
