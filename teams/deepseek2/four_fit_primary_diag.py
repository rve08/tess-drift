import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_fit_gaia as fg
for tic in fg.PAIR_PERIODS:
 row=fg.MORE[fg.MORE.tic==tic].iloc[0]; Pout=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); print('\n===',tic)
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/four_{tic}_{pair}_times.csv').sort_values('sector')
  for subset in ['p','s','both']:
   if subset=='p': t=d.t_p.to_numpy(); n=d.nrep.to_numpy(float); err=d.p_err.to_numpy()*fg.PAIR_PERIODS[tic][pair]*86400; typ=np.zeros(len(t))
   elif subset=='s': t=d.t_s.to_numpy(); n=d.nrep.to_numpy(float); err=d.s_err.to_numpy()*fg.PAIR_PERIODS[tic][pair]*86400; typ=np.ones(len(t))
   else: t=np.r_[d.t_p,d.t_s]; n=np.r_[d.nrep,d.nrep].astype(float); err=np.r_[d.p_err,d.s_err]*fg.PAIR_PERIODS[tic][pair]*86400; typ=np.r_[np.zeros(len(d)),np.ones(len(d))]
   sig=np.maximum(err,5.); G,M=fg.shapes(t,Pout,e,om,tp); X0=np.c_[np.ones_like(t),typ,n] if subset=='both' else np.c_[np.ones_like(t),n]
   q0,*_=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None); r0=(t-X0@q0)*86400; chi0=np.sum((r0/sig)**2)
   if subset=='both': X=np.c_[np.ones_like(t),typ,n,G,M]
   else: X=np.c_[np.ones_like(t),n,G,M]
   q1,*_=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None); r1=(t-X@q1)*86400; chi1=np.sum((r1/sig)**2); dof=len(t)-X.shape[1]
   # primary-only etc linear with G only d=0
   Xg=X[:,:-1]; qg,*_=np.linalg.lstsq(Xg/sig[:,None],t/sig,rcond=None); rg=(t-Xg@qg)*86400; chig=np.sum((rg/sig)**2)
   print(' %s %-4s chi lin %.1f Gonly %.1f GM %.1f dof%d  s_Gonly %.1fs ; s,d %.1f,%.1f s'%(pair,subset,chi0,chig,chi1,dof,qg[-1]*86400,q1[-2]*86400,q1[-1]*86400))
