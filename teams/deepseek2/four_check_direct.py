import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import four_data as fd
from four_timing import SPEC
for tic in ['306768262','11479549','195335089']:
 sp=SPEC[tic]; z=fd.load(tic); print('\n=====',tic)
 for lab in ['A','B']:
  P=sp['P'+lab]; cs=sp['c'+lab]
  print(' pair',lab)
  for zz in z:
   t=zz['t'];y=zz['y']; ph=(t/P)%1; out=[]
   for c in cs:
    u=((ph-c+.5)%1)-.5; m=np.abs(u)<.085; uu=u[m]; yy=y[m]-1
    # bin 17 bins
    edges=np.linspace(-.085,.085,35); idx=np.minimum(np.digitize(uu,edges)-1,33); prof=np.array([np.median(yy[idx==k]) if (idx==k).sum()>1 else np.nan for k in range(34)]); cent=(edges[:-1]+edges[1:])/2
    k=np.nanargmin(prof); # parabolic around k
    if 0<k<len(prof)-1 and np.isfinite(prof[k-1:k+2]).all():
     y0,y1,y2=prof[k-1:k+2]; off=.5*(y0-y2)/(y0-2*y1+y2); cc=cent[k]+off*(cent[1]-cent[0])
    else: cc=cent[k]
    out.append((round(cc,5),round(np.nanmin(prof),4)))
   print('  sec',zz['sector'],'minima',out)
