import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_fit_gaia as fg
rng=np.random.default_rng(20261225)
DATA={}
for tic in fg.PAIR_PERIODS:
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/four_{tic}_{pair}_times.csv'); t=np.r_[d.t_p,d.t_s]; n=np.r_[d.nrep,d.nrep].astype(float); typ=np.r_[np.zeros(len(d)),np.ones(len(d))]; sig=np.maximum(np.r_[d.p_err,d.s_err]*fg.PAIR_PERIODS[tic][pair]*86400,5.); X0=np.c_[np.ones_like(t),typ,n,typ*n]; DATA[(tic,pair)]=(t,sig,X0)
def dchi(tic,Pn,en,omn,tpn):
 tot=0
 for pair in ['A','B']:
  t,sig,X0=DATA[(tic,pair)]; G,M=fg.shapes(t,Pn,en,omn,tpn); include=fg.PAIR_PERIODS[tic][pair]**2/(2*np.pi*Pn)*86400>30; X=np.c_[X0,G] if not include else np.c_[X0,G,M]; q0=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None)[0]; q1=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None)[0]; c0=np.sum(((t-X0@q0)*86400/sig)**2); c1=np.sum(((t-X@q1)*86400/sig)**2); tot+=c0-c1
 return tot
for tic in fg.PAIR_PERIODS:
 row=fg.MORE[fg.MORE.tic==tic].iloc[0]; P=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); actual=dchi(tic,P,e,om,tp); print('\n',tic,'actual combined G+M (M only where >30s) dchi',round(actual,1))
 for mode in ['A','B']:
  vals=[]
  for k in range(300):
   Pn=100+1400*rng.random(); tpn=Pn*rng.random();
   if mode=='A': en=e; omn=om
   else: en=rng.uniform(0,0.8); omn=rng.uniform(0,2*np.pi)
   vals.append(dchi(tic,Pn,en,omn,tpn))
  vals=np.array(vals); print('  null'+mode+' exceed %.3f p95 %.0f median %.0f'%(np.mean(vals>=actual),np.percentile(vals,95),np.median(vals)))
