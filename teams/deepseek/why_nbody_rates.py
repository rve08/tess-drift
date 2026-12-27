"""High-accuracy rate function for the three-body fit (DOP853, units yr)."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
TEAM=Path(__file__).resolve().parent
sys.path.insert(0,str(TEAM)); import why_nbody as nb

# fitted observed linear rates at TREF
TARGET_OM=1.7696414022124278   # deg/yr
TARGET_OM_ERR=.02364085901765704
TARGET_I=.6218830177624951   # deg/yr derived from cdot and c_ref
TARGET_I_ERR=.01396

# priors from the Gaia DR4 NSS rows
PRIOR=dict(eout=(.41777515823480665,.18705028),
           iout=(88.60202438105011,5.252312),
           Omout=(75.81440809858748,5.8824883),
           wout=(24.78317133538149,33.099117),
           m3=(.5855,.0905),
           pout=(228.14370987831143,1.2589688))


def model_rates(O, eout=.417775, iout=88.602, Omout=75.814, wout=24.783, m3=.5855,
                pout=228.14371, flip=False, m12=3.50725,
                tmin=1494.0, tmax=3704.0, rtol=3e-9, nsamp=55):
    e_in=.14002731114535424; P_in=9.04168831773813; tref=nb.TREF
    y0=nb.initial_states(Omega_in=np.deg2rad(O), omega_in=np.deg2rad(132.81381397940677),
                         i_in=np.arccos(0.03460186905465908), e_in=e_in, P_in=P_in,
                         m1=2.2747025, m2=m12-2.2747025, m3=m3,
                         p_out=pout, e_out=eout, i_out=np.deg2rad(iout),
                         Om_out=np.deg2rad(Omout), w_out=np.deg2rad(wout),
                         tp_out=nb.TPOUT_BTJD, flip_outer=flip, M_in_ref=5.7125115781783)
    masses=(2.2747025,m12-2.2747025,m3)
    def to(t):
        te=np.linspace(0,(t-tref)/365.25,nsamp)
        s=solve_ivp(nb.rhs,(0,te[-1]),y0,args=masses,t_eval=te,method='DOP853',rtol=rtol,atol=1e-12,max_step=.01)
        if not s.success: raise RuntimeError(s.message)
        return te*365.25+tref,s.y.T
    tb,yb=to(tmin); tf,yf=to(tmax)
    T=np.r_[tb[::-1],tf[1:]];Y=np.r_[yb[::-1],yf[1:]]
    rt=nb.rates_from_times(T,Y,tmin=tmin,tmax=tmax,m1=2.2747025,m2=m12-2.2747025)
    return rt['omega_dot'],rt['inc_dot'],rt

if __name__=='__main__':
    # observed i rate from c and cdot at Tref
    c=.03460186905465908; cdot=-.010847406643022169
    i_dot=-cdot/np.sqrt(1-c*c)*180/np.pi
    print('observed target i dot',i_dot,'error',.00024494071849381205/np.sqrt(1-c*c)*180/np.pi)
    for O in [90,95,98,100]:
        o,i,rt=model_rates(O)
        print('nominal O',O,'omega',o,'inc',i,'e',rt['e_range'])
