import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd,time
import seven_data as sd
Q=sd.QUAD.copy(); Q['tic']=Q.tic.astype(str).str.replace('.0','',regex=False)
for tic in sd.TICS:
 row=Q[Q.tic==tic].iloc[0]; z=sd.load(tic); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z]); print('\n===',tic)
 for lab,P0,T0 in [('A',row.pair_A_d,row.T0_A_btjd),('B',row.pair_B_d,row.T0_B_btjd)]:
  def stat(P,nb=100):
   idx=np.minimum(((T/P)%1*nb).astype(int),nb-1); cnt=np.bincount(idx,minlength=nb); mean=np.bincount(idx,Y,nb)/np.maximum(cnt,1); return np.sum((Y-mean[idx])**2)
  # first modest scan +-0.3% 601
  Ps=np.linspace(P0*0.997,P0*1.003,601); vals=np.array([stat(P) for P in Ps]); i=np.argmin(vals)
  # fine around best +- 0.0003 P
  P1=Ps[i]; Ps2=np.linspace(P1*0.9997,P1*1.0003,201); vals2=np.array([stat(P) for P in Ps2]); P=Ps2[np.argmin(vals2)]
  print(lab,'P0 %.7f -> %.7f stat %.2f -> %.2f'%(P0,P,stat(P0),stat(P)))
