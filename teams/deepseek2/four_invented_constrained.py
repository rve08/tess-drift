import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
from scipy.optimize import lsq_linear
import four_fit_gaia as fg
rng=np.random.default_rng(20261225)
DATA={}
for tic in fg.PAIR_PERIODS:
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/four_{tic}_{pair}_times.csv'); t=np.r_[d.t_p,d.t_s]; n=np.r_[d.nrep,d.nrep].astype(float); typ=np.r_[np.zeros(len(d)),np.ones(len(d))]; sig=np.maximum(np.r_[d.p_err,d.s_err]*fg.PAIR_PERIODS[tic][pair]*86400,5.); X0=np.c_[np.ones_like(t),typ,n,typ*n]; DATA[(tic,pair)]=(t,sig,X0)
def dchi(tic,Pn,en,omn,tpn):
 tot=0
 for pair in ['A','B']:
  t,sig,X0=DATA[(tic,pair)]; G,M=fg.shapes(t,Pn,en,omn,tpn); include=fg.PAIR_PERIODS[tic][pair]**2/(2*np.pi*Pn)*86400>30; X=np.c_[X0,G] if not include else np.c_[X0,G,M]
  # scale by sig; X0 coeffs unconstrained; extra coeff s free; d >=0
  A=X/sig[:,None]; y=t/sig; lb=np.full(X.shape[1],-np.inf); ub=np.full(X.shape[1],np.inf)
  if include: lb[-1]=0
  q=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None)[0]; c0=np.sum(((t-X0@q)*86400/sig)**2)
  try: q1=lsq_linear(A,y,bounds=(lb,ub),tol=1e-12,lsmr_tol='auto').x
  except Exception as e: print('err',e); raise
  c1=np.sum(((t-X@q1)*86400/sig)**2); tot+=c0-c1
 return tot
for tic in fg.PAIR_PERIODS:
 row=fg.MORE[fg.MORE.tic==tic].iloc[0]; P=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); actual=dchi(tic,P,e,om,tp); print('\n',tic,'actual combined dchi constrained',round(actual,1))
 for mode in ['A']:
  vals=[]
  for k in range(300):
   Pn=100+1400*rng.random(); tpn=Pn*rng.random(); en=e; omn=om; vals.append(dchi(tic,Pn,en,omn,tpn))
  vals=np.array(vals); print('  null'+mode+' exceed %.3f p95 %.0f median %.0f'%(np.mean(vals>=actual),np.percentile(vals,95),np.median(vals)))
