import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import four_data as fd
PAIRS={'470026602':(1.772187,1.4225802),'306768262':(2.611144,1.7289645),'11479549':(2.75347,2.8234774),'195335089':(1.134705,0.678956)}
for tic,(PA,PB) in PAIRS.items():
 z=fd.load(tic); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z])
 print('\n===',tic)
 for lab,P0 in [('A',PA),('B',PB)]:
  ph=(T/P0)%1; nb=100; idx=np.minimum((ph*nb).astype(int),nb-1); prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
  print(lab,P0,'min',np.nanmin(prof),'minphase',((np.nanargmin(prof)+.5)/nb),'profile:',' '.join('%.2f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,4)))
 # per sector maybe pairs overlap;
