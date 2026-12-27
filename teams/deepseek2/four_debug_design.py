import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_fit_gaia as fg
from scipy.optimize import least_squares
for tic in [470026602]:
 row=fg.MORE[fg.MORE.tic==tic].iloc[0]; Pout=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg); print(tic)
 for pair in ['A','B']:
  d=pd.read_csv(f'teams/deepseek2/four_{tic}_{pair}_times.csv'); p=d[['t_p','nrep','p_err']].rename(columns={'t_p':'t','p_err':'err'});p['typ']=0.; s=d[['t_s','nrep','s_err']].rename(columns={'t_s':'t','s_err':'err'});s['typ']=1.; q=pd.concat([p,s],ignore_index=True); t=q.t.to_numpy();typ=q.typ.to_numpy();n=q.nrep.to_numpy(float);sig=np.maximum(q.err.to_numpy()*fg.PAIR_PERIODS[tic][pair]*86400,5.); G,M=fg.shapes(t,Pout,e,om,tp); print('pair',pair,'n',len(t),'G range',G.min(),G.max(),'M range',M.min(),M.max(),'corrGM',np.corrcoef(G,M)[0,1], 'corr nG',np.corrcoef(n,G)[0,1],'corr nM',np.corrcoef(n,M)[0,1])
  # design fit with bounds d>=0 via least_squares; params T0p,T0s,P,s,d (t in days)
  def res(th):
   T0p,T0s,P,s,dd=th; pred=T0p+ (typ==1)*(T0s-T0p)+P*n+s*G+dd*M; return (t-pred)*86400/sig
  x0=[t.min(),t.min()+0.0,fg.PAIR_PERIODS[tic][pair],0,0]
  # better initial from linear fit q0
  X=np.c_[np.ones_like(t),typ,n]; q0,*_=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None); x0=[q0[0],q0[0]+q0[1],q0[2],0.001,0.0001]
  rr=least_squares(res,x0,bounds=([-1e5,-1e5,fg.PAIR_PERIODS[tic][pair]-.01,-1000,0],[1e5,1e5,fg.PAIR_PERIODS[tic][pair]+.01,1000,1000]),max_nfev=5000)
  print('  constrained',rr.x,'chi2',np.sum(rr.fun**2),'s sec',rr.x[3]*86400,'d sec',rr.x[4]*86400)
