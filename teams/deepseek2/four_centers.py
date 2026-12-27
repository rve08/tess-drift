import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
from scipy.signal import find_peaks
import four_data as fd
PAIRS={'470026602':(1.772187,1.4225802),'306768262':(2.611144,1.7289645),'11479549':(2.75347,2.8234774),'195335089':(1.134705,0.678956)}
for tic,(PA,PB) in PAIRS.items():
 z=fd.load(tic); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z])
 print('\n===',tic)
 for lab,P0 in [('A',PA),('B',PB)]:
  ph=(T/P0)%1; nb=200; idx=np.minimum((ph*nb).astype(int),nb-1); prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
  # smooth small
  from scipy.ndimage import median_filter
  sm=median_filter(prof,size=3,mode='wrap')
  pk,props=find_peaks(-sm,prominence=0.001)
  sel=sorted([(props['prominences'][i], (pk[i]+.5)/nb, sm[pk[i]], prof[pk[i]]) for i in range(len(pk))],reverse=True)[:10]
  print(' ',lab,'candidate minima:')
  for pr,phk,v,v0 in sel[:6]: print('    phase %.3f depth %.4f prom %.4f'%(phk,1-v,pr))
