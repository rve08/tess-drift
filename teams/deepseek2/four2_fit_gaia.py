import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_fit_gaia as fg
for tic in fg.PAIR_PERIODS:
 row=fg.MORE[fg.MORE.tic==tic].iloc[0]; Pout=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); print('\n===',tic)
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/four2_{tic}_times.csv'); d=d[d.pair==pair].sort_values('sector'); t=np.r_[d.t_p,d.t_s]; n=np.r_[d.nrep,d.nrep].astype(float); typ=np.r_[np.zeros(len(d)),np.ones(len(d))]; sig=np.maximum(np.r_[d.p_err,d.s_err]*fg.PAIR_PERIODS[tic][pair]*86400,5.)
  G,M=fg.shapes(t,Pout,e,om,tp); X0=np.c_[np.ones_like(t),typ,n,typ*n]; X=np.c_[X0,G];
  q0,*_=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None); c0=np.sum(((t-X0@q0)*86400/sig)**2)
  qG,*_=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None); cG=np.sum(((t-X@qG)*86400/sig)**2); sG=qG[-1]*86400
  incl=fg.PAIR_PERIODS[tic][pair]**2/(2*np.pi*Pout)*86400>30
  if incl:
   XM=np.c_[X0,G,M]; qM,*_=np.linalg.lstsq(XM/sig[:,None],t/sig,rcond=None); cM=np.sum(((t-XM@qM)*86400/sig)**2); print(' ',pair,'n',len(t),'chi0 %.1f G %.1f GM %.1f dof? sG %.1f sM,dM %.0f,%.0f'%(c0,cG,cM,sG,qM[-2]*86400,qM[-1]*86400))
  else: print(' ',pair,'n',len(t),'chi0 %.1f G %.1f  sG %.1f inclM false'%(c0,cG,sG))

