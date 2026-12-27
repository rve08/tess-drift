import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_fit_gaia as fg
rng=np.random.default_rng(20261225)
def fit_delta(tic,pair,shapeG,shapeM=None,includeM=False):
 d=pd.read_csv(f'teams/deepseek2/four_{tic}_{pair}_times.csv').sort_values('sector'); t=np.r_[d.t_p,d.t_s]; n=np.r_[d.nrep,d.nrep].astype(float); typ=np.r_[np.zeros(len(d)),np.ones(len(d))]; sig=np.maximum(np.r_[d.p_err,d.s_err]*fg.PAIR_PERIODS[tic][pair]*86400,5.)
 X0=np.c_[np.ones_like(t),typ,n,typ*n]; X=np.c_[X0,shapeG]
 if includeM: X=np.c_[X,shapeM]
 q0,*_=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None); chi0=np.sum(((t-X0@q0)*86400/sig)**2)
 q1,*_=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None); chi1=np.sum(((t-X@q1)*86400/sig)**2)
 return chi0,chi1,q1
res={}
for tic in fg.PAIR_PERIODS:
 row=fg.MORE[fg.MORE.tic==tic].iloc[0]; Pout=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); print('\n===',tic)
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/four_{tic}_{pair}_times.csv'); t=np.r_[d.t_p,d.t_s]; typ=np.r_[np.zeros(len(d)),np.ones(len(d))]; n=np.r_[d.nrep,d.nrep].astype(float)
  G,M=fg.shapes(t,Pout,e,om,tp); chi0,chiG,qG=fit_delta(tic,pair,G); incM=fg.PAIR_PERIODS[tic][pair]**2/(2*np.pi*Pout)*86400>30
  if incM: _,chiGM,qGM=fit_delta(tic,pair,G,M,True); dG=chi0-chiG; dGM=chi0-chiGM
  else: chiGM=np.nan;dGM=np.nan;dG=chi0-chiG
  print(pair,'chi0 %.0f chiG %.0f dG %.0f sG %.0f'%(chi0,chiG,dG,qG[-1]*86400),'chiGM %.0f dGM %.0f'%(chiGM,dGM))
  # null A: same e,omega random P,tp
  dd=[]; ddm=[]
  for k in range(300):
   Pn=100+1400*rng.random(); tpn=Pn*rng.random(); Gn,Mn=fg.shapes(t,Pn,e,om,tpn); c0,cG,_=fit_delta(tic,pair,Gn); dd.append(c0-cG)
   if incM: cM=fit_delta(tic,pair,Gn,Mn,True)[1]; ddm.append(c0-cM)
  dd=np.array(dd); ddm=np.array(ddm); print('  nullA dG 95/median %.0f/%.0f exceed %.3f'%(np.percentile(dd,95),np.median(dd),np.mean(dd>=dG)), 'dGM exceed %.3f'%((np.mean(ddm>=dGM) if incM else np.nan)))
  # null B random e omega too
  ddB=[]; ddMB=[]
  for k in range(300):
   Pn=100+1400*rng.random(); tpn=Pn*rng.random(); en=rng.uniform(0,0.8); omn=rng.uniform(0,2*np.pi); Gn,Mn=fg.shapes(t,Pn,en,omn,tpn); c0,cG,_=fit_delta(tic,pair,Gn); ddB.append(c0-cG)
   if incM: cM=fit_delta(tic,pair,Gn,Mn,True)[1]; ddMB.append(c0-cM)
  ddB=np.array(ddB); ddMB=np.array(ddMB); print('  nullB dG 95/median %.0f/%.0f exceed %.3f'%(np.percentile(ddB,95),np.median(ddB),np.mean(ddB>=dG)), 'dGM exceed %.3f'%((np.mean(ddMB>=dGM) if incM else np.nan)))
  res[(tic,pair)]=(dG,dGM,np.mean(dd>=dG),np.mean(ddB>=dG))
print('\nSummary')
for k,v in res.items(): print(k,v)
