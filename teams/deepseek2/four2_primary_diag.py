import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_fit_gaia as fg
for tic in fg.PAIR_PERIODS:
 row=fg.MORE[fg.MORE.tic==tic].iloc[0]; P=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); print('\n===',tic)
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/four2_{tic}_times.csv'); d=d[d.pair==pair].sort_values('sector');
  for typ in ['p','s']:
   t=d['t_'+typ].to_numpy(); n=d.nrep.to_numpy(float); sig=np.maximum(d[typ+'_err'].to_numpy()*fg.PAIR_PERIODS[tic][pair]*86400,5.); G,M=fg.shapes(t,P,e,om,tp); X0=np.c_[np.ones_like(t),n]; X=np.c_[X0,G]
   q0=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None)[0]; q1=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None)[0]; c0=np.sum(((t-X0@q0)*86400/sig)**2); c1=np.sum(((t-X@q1)*86400/sig)**2); print(' ',pair,typ,'n',len(t),'chi0 %.1f G %.1f dchi %.1f sG %.1f'%(c0,c1,c0-c1,q1[-1]*86400))
