import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import leftover_search as ls
secs=ls.load_clean()
P=8.725535
for z in secs:
    ph=((z['t']-ls.T0_MAIN)/P)%1
    # bin 20 bins
    edges=np.linspace(0,1,21); m=[]
    for k in range(20):
        q=(ph>=edges[k])&(ph<edges[k+1]); m.append(np.mean(z['y'][q])-1 if q.sum() else np.nan)
    print(z['sector'],'minbin',np.nanmin(m),'maxbin',np.nanmax(m),'mean',np.nanmean(m),'std',np.nanstd(m))
# combined fold at 8.7255, 50 bins
T=np.concatenate([z['t'] for z in secs]); Y=np.concatenate([z['y'] for z in secs]); S=np.concatenate([np.full(len(z['t']),z['sector']) for z in secs])
ph=((T-ls.T0_MAIN)/P)%1
edges=np.linspace(0,1,51); 
from scipy.stats import binned_statistic
for k in range(50):
    q=(ph>=edges[k])&(ph<edges[k+1])
    print('%.2f %.4f %d'%(0.5*(edges[k]+edges[k+1]),np.mean(Y[q])-1,q.sum()))
