import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import short_data as sd
for tic,P0 in [('249892331',3.0163),('143603179',2.8777)]:
 print('\n',tic)
 for z in sd.load(tic,'QLP',repair=True):
  T=z['t'];Y=z['y']
  def stat(P):
   idx=np.minimum((((T/P)%1)*200).astype(int),199); cnt=np.bincount(idx,minlength=200); mean=np.bincount(idx,Y,200)/np.maximum(cnt,1); return np.sum((Y-mean[idx])**2)
  Ps=np.linspace(P0*0.995,P0*1.005,4001); vals=np.array([stat(P) for P in Ps]); print(z['sector'],'P',Ps[np.argmin(vals)],'min',vals.min())
