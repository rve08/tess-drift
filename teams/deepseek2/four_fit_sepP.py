import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_fit_gaia as fg
for tic in fg.PAIR_PERIODS:
 row=fg.MORE[fg.MORE.tic==tic].iloc[0]; Pout=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); print('\n===',tic)
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/four_{tic}_{pair}_times.csv').sort_values('sector'); t=np.r_[d.t_p,d.t_s]; n=np.r_[d.nrep,d.nrep].astype(float); typ=np.r_[np.zeros(len(d)),np.ones(len(d))]; sig=np.maximum(np.r_[d.p_err,d.s_err]*fg.PAIR_PERIODS[tic][pair]*86400,5.)
  G,M=fg.shapes(t,Pout,e,om,tp)
  X0=np.c_[np.ones_like(t),typ,n,typ*n]; X=np.c_[X0,G,M]
  q0,*_=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None); r0=(t-X0@q0)*86400; chi0=np.sum((r0/sig)**2)
  q1,*_=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None); r1=(t-X@q1)*86400; chi1=np.sum((r1/sig)**2); dof=len(t)-X.shape[1]
  print(' pair',pair,'chi2 sepP lin %.1f -> G,M %.1f dof%d  s=%.1fs d=%.1fs  Pslopes %s'%(chi0,chi1,dof,q1[-2]*86400,q1[-1]*86400,np.round(q1[2:4],9)))
  # G-only
  Xg=np.c_[X0,G];qg,*_=np.linalg.lstsq(Xg/sig[:,None],t/sig,rcond=None);rg=(t-Xg@qg)*86400;print('    Gonly chi2 %.1f s %.1f'%(np.sum((rg/sig)**2),qg[-1]*86400))
