import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_fit_gaia as fg
for tic in fg.PAIR_PERIODS:
 row=fg.MORE[fg.MORE.tic==tic].iloc[0]; Pout=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); print('\n===',tic,'Pout',Pout,'e',e,'tp',tp,'om',row.omega_deg)
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/four_{tic}_{pair}_times.csv').sort_values('sector'); p=d[['t_p','nrep','p_err']].rename(columns={'t_p':'t','p_err':'err'});p['typ']=0.; s=d[['t_s','nrep','s_err']].rename(columns={'t_s':'t','s_err':'err'});s['typ']=1.; q=pd.concat([p,s],ignore_index=True); t=q.t.to_numpy();typ=q.typ.to_numpy();n=q.nrep.to_numpy(float);sig=np.maximum(q.err.to_numpy()*fg.PAIR_PERIODS[tic][pair]*86400,5.)
  G,M=fg.shapes(t,Pout,e,om,tp); include=fg.PAIR_PERIODS[tic][pair]**2/(2*np.pi*Pout)*86400>30
  tm=t.mean(); X0=np.c_[np.ones_like(t),typ,(t-tm)/365.25] # linear P allowed via time? Better: use n*P; but use our Pfit linear
  q0,*_=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None); r0=(t-X0@q0)*86400; chi0=np.sum((r0/sig)**2)
  # fit with n fixed P linear per-pair P from q0? X uses (t-tm)/365.25 representing period drift; equivalently n
  if include:
   X=np.c_[np.ones_like(t),typ,(t-tm)/365.25,G,M]
  else:
   X=np.c_[np.ones_like(t),typ,(t-tm)/365.25,G]
  q1,*_=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None);r1=(t-X@q1)*86400;chi1=np.sum((r1/sig)**2)
  cov=np.linalg.pinv((X/sig[:,None]).T@(X/sig[:,None])); se=np.sqrt(np.diag(cov))*86400
  print(' pair',pair,'inclM',include,'chi0 %.1f chi1 %.1f dof%d'%(chi0,chi1,len(t)-X.shape[1]),'s,d days',q1[3:],'s sec %.1f se %.1f'%(q1[3]*86400,se[3]),'d',q1[4]*86400 if include else None)
  # evaluate chi for fixed s0 from a0, d free
  a0=row.photocentre_a_mas/row.parallax_mas*499.004784*np.sin(np.radians(row.incl_deg)); print('   a0lighttime sec',a0,'a0_mas/plx',row.photocentre_a_mas/row.parallax_mas)
  for s_fix in [a0,-a0,0]:
   # subtract s_fix*G from t, fit linear + d if include
   if include: XX=np.c_[np.ones_like(t),typ,(t-tm)/365.25,M]
   else: XX=np.c_[np.ones_like(t),typ,(t-tm)/365.25]
   yy=(t - s_fix/86400*G); qq,*_=np.linalg.lstsq(XX/sig[:,None],yy/sig,rcond=None); rr=(yy-XX@qq)*86400; print('   s_fix %.1f chi2 %.1f d %.1f'%(s_fix,np.sum((rr/sig)**2),qq[3]*86400 if include else float('nan')))
