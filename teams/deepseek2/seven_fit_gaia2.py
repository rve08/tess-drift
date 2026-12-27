import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_fit_gaia as fg
import seven_data as sd
Q=sd.QUAD.copy(); Q['tic']=Q.tic.astype(str).str.replace('.0','',regex=False)
for tic in sd.TICS:
 row=Q[Q.tic==tic].iloc[0]; Po=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); print('\n===',tic,'Po %.1f ±%.1f e%.3f om%.1f'%(Po,row.P_out_err,e,row.omega_deg))
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/seven_{tic}_times.csv'); d=d[d.pair==pair].sort_values('sector'); d=d[np.isfinite(d.t_s)]
  if len(d)==0: continue
  t=np.r_[d.t_p,d.t_s]; n=np.r_[d.nrep,d.nrep].astype(float); typ=np.r_[np.zeros(len(d)),np.ones(len(d))]; sig=np.maximum(np.r_[d.p_err,d.s_err]*d.PairP.iloc[0] if False else np.r_[d.p_err,d.s_err]* (row.pair_A_d if pair=='A' else row.pair_B_d)*86400,5.)
  G,M=fg.shapes(t,Po,e,om,tp); X0=np.c_[np.ones_like(t),typ,n,typ*n]; q0=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None)[0]; c0=np.sum(((t-X0@q0)*86400/sig)**2)
  X=np.c_[X0,G];qG=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None)[0]; cG=np.sum(((t-X@qG)*86400/sig)**2); sG=qG[-1]*86400
  inc=(row.pair_A_d if pair=='A' else row.pair_B_d)**2/(2*np.pi*Po)*86400>30
  if inc:
   XM=np.c_[X0,G,M];qM=np.linalg.lstsq(XM/sig[:,None],t/sig,rcond=None)[0]; cM=np.sum(((t-XM@qM)*86400/sig)**2); print(' ',pair,'n',len(t),'chi0 %.0f G %.0f GM %.0f sG %.0f sM %.0f dM %.0f'%(c0,cG,cM,sG,qM[-2]*86400,qM[-1]*86400))
  else: print(' ',pair,'n',len(t),'chi0 %.0f G %.0f sG %.0f (M omitted)'%(c0,cG,sG))

