import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
from four_periods import centers
import four_data as fd
CH={'470026602':(1.771909,1.4224822),'306768262':(2.611112,1.7289645),'11479549':(2.753438,2.8234774),'195335089':(1.134705,0.67895)}
for tic,(PA,PB) in CH.items():
 z=fd.load(tic); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z]); print('\n',tic)
 for lab,P in [('A',PA),('B',PB)]:
  print(' ',lab,P,centers(T,Y,P,nbin=200,prom=0.0005,take=4)[:4])
