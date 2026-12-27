import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import four_data as fd
from four_timing import SPEC
tic='11479549'; sp=SPEC[tic]; z=fd.load(tic); P=sp['PA']; cs=sp['cA']
for sec in [14,15,41,55,75,81,82]:
 zz=[q for q in z if q['sector']==sec][0]; t=zz['t'];y=zz['y']; print('\nsec',sec,'n',len(t))
 for cc in cs:
  u=((t/P-cc+.5)%1)-.5; m=abs(u)<.08; uu=u[m];yy=y[m]-1
  bins=np.linspace(-.08,.08,17); idx=np.minimum(np.digitize(uu,bins)-1,15)
  prof=np.array([np.median(yy[idx==k]) if (idx==k).sum()>1 else np.nan for k in range(16)])
  print(' c',cc,' '.join('%+.3f:%.3f'%(bins[k]+.005,prof[k]) for k in range(16)))
