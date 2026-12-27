import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import short_data as sd
tic='249892331'; Pglob=3.016201692285514; T0p=0.023136462145416956
for z in sd.load(tic,'QLP',repair=True):
 T=z['t'];Y=z['y']; sec=z['sector']
 # local PDM period scan
 Ps=np.linspace(3.014,3.0185,3001)
 def stat(P):
  idx=np.minimum(((T/P)%1*200).astype(int),199); cnt=np.bincount(idx,minlength=200); mean=np.bincount(idx,Y,200)/np.maximum(cnt,1); return np.sum((Y-mean[idx])**2)
 vals=np.array([stat(P) for P in Ps]); Ploc=Ps[np.argmin(vals)]
 ph=(T/Ploc)%1; nb=400; idx=np.minimum((ph*nb).astype(int),nb-1); prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
 # find local minima
 mins=[k for k in range(nb) if np.isfinite(prof[k]) and prof[k]<0.98 and prof[k]<=np.nanmin(prof[(k-2)%nb: (k+3)%nb] if k>=2 and k<nb-2 else np.r_[prof[k-2:],prof[:k+3]])]
 # simpler top two separated
 order=np.argsort(prof); chosen=[]
 for k in order:
  if all(min(abs(k-j),nb-abs(k-j))>20 for j in chosen):
   chosen.append(k)
  if len(chosen)==2: break
 print('\nsector',sec,'Ploc',Ploc,'mins',chosen,[round(prof[k],3) for k in chosen])
 times=[]
 for k in chosen:
  # quadratic centroid on magnitude-like 1-flux around min
  ks=np.array([(k-3)%nb,(k-2)%nb,(k-1)%nb,k,(k+1)%nb,(k+2)%nb,(k+3)%nb])
  # local parabola around k using neighbors k-1,k,k+1
  y0,y1,y2=prof[(k-1)%nb],prof[k],prof[(k+1)%nb]
  off=0.5*(y0-y2)/(y0-2*y1+y2) if (y0-2*y1+y2)!=0 else 0
  phase=(k+off+0.5)/nb
  # N near sector mid
  N=round(np.median(T)/Ploc-phase)
  tt=(N+phase)*Ploc
  times.append((phase,tt,N))
 print(' times',times)
 # compare first min to global ephem: choose type by closeness
 for phase,tt,N in times:
  oc=(tt-(T0p+Pglob*round((tt-T0p)/Pglob)))*86400
  print('  phase %.4f N %d oc vs ephem %.1f s'%(phase,N,oc))
