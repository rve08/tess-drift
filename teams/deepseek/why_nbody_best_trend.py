"""Extract omega/i(t) along the best-fitting three-body solution."""
from pathlib import Path
import sys,json
import numpy as np,pandas as pd
from scipy.integrate import solve_ivp
TEAM=Path(__file__).resolve().parent; sys.path.insert(0,str(TEAM)); import why_nbody as nb

def build_and_integrate(jsonfile,outcsv):
 j=json.loads((TEAM/jsonfile).read_text()); x=j['x']; O,eout,iout,Omout,wout,m3,m12=x
 y0=nb.initial_states(Omega_in=np.deg2rad(O),omega_in=np.deg2rad(132.81381397940677),i_in=np.arccos(.03460186905465908),
                      e_in=.14002731114535424,P_in=9.04168831773813,m1=2.2747025,m2=m12-2.2747025,m3=m3,
                      p_out=nb.POUT_D,e_out=eout,i_out=np.deg2rad(iout),Om_out=np.deg2rad(Omout),w_out=np.deg2rad(wout),
                      tp_out=nb.TPOUT_BTJD,M_in_ref=5.7125115781783)
 def to(t):
  te=np.linspace(0,(t-nb.TREF)/365.25,140)
  s=solve_ivp(nb.rhs,(0,te[-1]),y0,args=(2.2747025,m12-2.2747025,m3),t_eval=te,method='DOP853',rtol=3e-9,atol=1e-12,max_step=.01)
  return te*365.25+nb.TREF,s.y.T
 tb,yb=to(2014.0/12*365.25-0) # arbitrary early 2014 calendar via BTJD 1400
 # use 1400 BTJD explicitly to match plots
 tb,yb=to(1400.0); tf,yf=to(4800.0)
 T=np.r_[tb[::-1],tf[1:]];Y=np.r_[yb[::-1],yf[1:]]
 rows=[]
 for t,y in zip(T,Y):
  el=nb.inner_elements(y,m1=2.2747025,m2=m12-2.2747025)
  rows.append(dict(t=float(t),i_deg=np.degrees(el['i']),omega_deg=np.degrees(el['omega']),e=el['e'],Omega_deg=np.degrees(el['Omega'])))
 pd.DataFrame(rows).to_csv(TEAM/outcsv,index=False)
 print('wrote',outcsv,'n',len(rows),'i range',rows[0]['i_deg'],rows[-1]['i_deg'])
if __name__=='__main__':
 p='nbody_fit_constrained.json' if (TEAM/'nbody_fit_constrained.json').exists() else 'nbody_fit_nominal.json'
 build_and_integrate(p,'nbody_best_trend.csv')
 print('from',p)
