import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np, pandas as pd
from scipy.optimize import least_squares
import rvs_fit as rf
d=rf.load(); t=d['t_btjd'].to_numpy(float); v=d['radial_velocity'].to_numpy(float); sig=d['radial_velocity_error'].to_numpy(float)
tref=2700.; vo=rf.outer_v(t)
def lin(t,vo_on=True,P=None):
    if P is None: P=rf.P_IN
    X=[np.ones_like(t),np.cos(2*np.pi*(t-tref)/P),np.sin(2*np.pi*(t-tref)/P)]
    if vo_on: X.append(vo)
    return np.array(X).T
for lab,vv in [('raw',v),('+bary',v+d['rad_vel_bary_corr'].to_numpy(float)),('-bary',v-d['rad_vel_bary_corr'].to_numpy(float))]:
    for vo_on in (False,True):
        X=lin(t,vo_on); q,*_=np.linalg.lstsq(X/sig[:,None],vv/sig,rcond=None); r=vv-X@q; ch=np.sum((r/sig)**2)
        print('%-5s outer=%s chi2 %.1f K_in %.2f'%(lab,vo_on,ch,np.hypot(q[1],q[2])), 'outer_scale' if vo_on else '', round(q[3],3) if vo_on else '')
# nonlinear fit with free P_in, and maybe e_in=0
for vo_on in (False,True):
    def resid(x):
        P,kin,ph,gam=x
        m=gam+kin*np.cos(2*np.pi*(t-tref)/P+ph)
        if vo_on: m=m+outer_scale[np.argmin(abs(np.linspace(0,1,2)-vo_on))]*vo if False else m
        return (v-m)/sig
    # use least squares with outer amplitude linear profiled: skip for free P
for vo_on in (False,True):
    def resid(x):
        P,kin,ph,gam=x
        m=gam+kin*np.cos(2*np.pi*(t-tref)/P+ph)
        if vo_on:
            # profile outer scale by solving linear for scale
            pass
        return (v-m)/sig
# simpler: grid P_in around 1.787, linear solve
for P in [1.786,1.7865,1.7870458807155059,1.7875,1.788]:
    for vo_on in (False,True):
        X=lin(t,vo_on,P=P); q,*_=np.linalg.lstsq(X/sig[:,None],v/sig,rcond=None); r=v-X@q
        print('P %.6f outer=%s chi2 %.1f K_in %.2f'%(P,vo_on,np.sum((r/sig)**2),np.hypot(q[1],q[2])))
# scipy nonlinear with outer amplitude free too
from scipy.optimize import least_squares
def res(x):
    P,kin,ph,gam,kout=x
    return (v-(gam+kin*np.cos(2*np.pi*(t-tref)/P+ph)+kout*vo))/sig
r=least_squares(res,[1.78704588,87,0,-27,-1],max_nfev=2000)
print('nl free P,Kin,ph,gam,kout:',r.x,'chi2',2*r.cost)
