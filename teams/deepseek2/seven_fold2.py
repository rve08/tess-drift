import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import seven_data as sd
Q=sd.QUAD.copy(); Q['tic']=Q.tic.astype(str).str.replace('.0','',regex=False)
R={'309025182':(1.4013281,1.6804923),'250119205':(2.42668,5.0970194),'140328928':(2.3000230,2.6889904),'273919067':(2.1394278,3.1914457),'278352276':(12.3793232,18.8164032),'434452777':(0.4499207,8.0642385),'190895730':(0.4591238,0.6589493)}
for tic in sd.TICS:
 row=Q[Q.tic==tic].iloc[0]; z=sd.load(tic); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z]); print('\n=========',tic)
 for lab,P0 in zip(['A','B'],R[tic]):
  # use T0 from quad but phase shift arbitrary; choose T0=0
  ph=(T/P0)%1; nb=200; idx=np.minimum((ph*nb).astype(int),nb-1); prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
  mins=[k for k in range(nb) if np.isfinite(prof[k]) and prof[k]<0.99 and prof[k]<=prof[(k-1)%nb] and prof[k]<=prof[(k+1)%nb]]
  print(' ',lab,'P',P0,'min',round(np.nanmin(prof),3),'minima',[(round((k+.5)/nb,3),round(prof[k],3)) for k in mins][:10]); print('   ',' '.join('%.2f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,10)))
