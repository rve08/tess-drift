import pandas as pd,numpy as np
for tic in ['249892331','143603179']:
 r=pd.read_csv(f'teams/deepseek2/short_{tic}_ps.csv')
 typ=[]; t=[]; nn=[]
 for col in ['p','s']:
  typ += [col]*len(r); t += list(r[f't_{col}']); nn += list(r.nrep)
 t=np.array(t); nn=np.array(nn,float); typ=np.array(typ)
 X=np.c_[np.ones(len(t)),(typ=='s').astype(float),nn]
 q,*_=np.linalg.lstsq(X,t,rcond=None); res=(t-X@q)*86400
 print('\n===',tic,'shared Pfit',q[2],'T0p',q[0],'T0s',q[1]+q[0])
 for s in ['p','s']:
  m=typ==s; print(s,'oc_s',np.round(res[m],1))
 print('separations s:',np.round((res[typ=='s']-res[typ=='p']),1))
 # weighted estimate of generated O-C; fit linear in time to p/s residual separately maybe
