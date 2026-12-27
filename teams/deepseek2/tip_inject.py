import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import tip_data as td, tip_screen as ts
sel=pd.read_csv('teams/deepseek2/tip_selected.csv',dtype={'tic':str}); row=sel[sel.tic=='324936149'].iloc[0]
orig=td.load
def load_inj(tic,f=0.20): # scale all deviations from 1 by linear factor 1 +-f
 z=orig(tic); allt=np.concatenate([q['t'] for q in z]); tm=allt.mean(); span=allt.max()-allt.min()
 for q in z:
  fac=1+f*(q['t']-tm)/span; q['y']=1+(q['y']-1)*fac
 return z
for f in [0,0.20,0.40]:
 td.load=lambda t,f=f: load_inj(t,f)
 r=ts.screen_one(row)
 print('INJECT f',f,'candidates',len(r['candidates']))
 for ci,c in enumerate(r['candidates']):
  fdf=pd.DataFrame(c['fits']); t=fdf.tmid.to_numpy()/365.25; x=t-t.mean()
  for nm,val,err in [('D',fdf.depth.to_numpy(),fdf.depth_err.to_numpy()),('W',np.log(fdf.width.to_numpy()),fdf.logw_err.to_numpy())]:
   w=1/np.maximum(err,1e-9); X=np.c_[np.ones(len(x)),x]; q=np.linalg.lstsq(X*w[:,None],val*w,rcond=None)[0]; rr=(val-X@q)*w; sc=max(1,np.sqrt((rr**2).sum()/max(1,len(x)-2))); C=np.linalg.inv((X*w[:,None]).T@(X*w[:,None]))*sc**2; print('  cand',ci,nm,'slope/yr %.4f sig %.2f'%(q[1],q[1]/np.sqrt(C[1,1])))
