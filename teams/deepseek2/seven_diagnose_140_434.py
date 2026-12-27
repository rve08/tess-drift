import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import seven_data as sd
from scipy.ndimage import median_filter
from scipy.signal import find_peaks
# 434 B at original P0, phase t/P
z=sd.load('434452777'); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z])
for P in [8.041,8.0642385]:
 ph=(T/P)%1;nb=200;idx=np.minimum((ph*nb).astype(int),nb-1);prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
 print('434 B P',P,'min',np.nanmin(prof),'at', (np.nanargmin(prof)+.5)/nb)
 sm=median_filter(prof,size=5,mode='wrap'); pk,pr=find_peaks(-sm,prominence=.004); print([(round((k+.5)/nb,3),round(sm[k],3),round(pr['prominences'][i],3)) for i,k in enumerate(pk)])
# 140 B masked A
z=sd.load('140328928'); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z])
PA=2.300023; cA=[.028,.492]; phA=(T/PA)%1; keep=np.ones(len(T),bool)
for c in cA: keep &= np.abs(((phA-c+.5)%1)-.5)>.09
print('140 masked fraction',keep.mean())
def stat(P):
 idx=np.minimum(((T[keep]/P)%1*100).astype(int),99); cnt=np.bincount(idx,minlength=100);mean=np.bincount(idx,Y[keep],100)/np.maximum(cnt,1);return np.sum((Y[keep]-mean[idx])**2)
for P0 in [2.6959,2.6889904,2.6959*.999,2.6959*1.001,2.7]:
 print(' P',P0,'stat',stat(P0))
Ps=np.linspace(2.68,2.71,601); vals=np.array([stat(P) for P in Ps]); print('best',Ps[np.argmin(vals)],vals.min())
# profile at best and original
for P in [2.6959,Ps[np.argmin(vals)]]:
 ph=(T[keep]/P)%1;nb=200;idx=np.minimum((ph*nb).astype(int),nb-1);prof=np.array([np.median(Y[keep][idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
 sm=median_filter(prof,size=5,mode='wrap');pk,pr=find_peaks(-sm,prominence=.002); print(' P',P,'min',np.nanmin(sm),'peaks',[(round((k+.5)/nb,3),round(sm[k],4),round(pr['prominences'][i],4)) for i,k in enumerate(pk)][:10])
