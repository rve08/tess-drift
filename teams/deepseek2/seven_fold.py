import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import seven_data as sd
Q=sd.QUAD; Q['tic']=Q.tic.astype(str).str.replace('.0','',regex=False).str.split('.').str[0].str.zfill(0)
for tic in sd.TICS:
 row=Q[Q.tic==tic].iloc[0]; z=sd.load(tic); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z]); print('\n=========',tic,'n',len(T),'t',round(T.min()),round(T.max()),'rms',round(np.std(Y),4),'data', [(q['sector'],q['provenance'],q['n']) for q in z])
 for lab,Pc,T0 in [('A',row.pair_A_d,row.T0_A_btjd),('B',row.pair_B_d,row.T0_B_btjd)]:
  ph=((T-T0)/Pc)%1; nb=100; idx=np.minimum((ph*nb).astype(int),nb-1); prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
  # local minima
  mins=[k for k in range(nb) if np.isfinite(prof[k]) and prof[k]<0.99 and prof[k]<=prof[(k-1)%nb] and prof[k]<=prof[(k+1)%nb]]
  print(' ',lab,'P',Pc,'T0',T0,'min',np.nanmin(prof),'minima',[(round((k+.5)/nb,3),round(prof[k],3)) for k in mins])
  print('   ',' '.join('%.2f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,5)))
