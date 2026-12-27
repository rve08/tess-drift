import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import lc_model as lm
G=lm.load_for_fit(400.)
for g in G[:4]:
    print(g['sector'],g['typ'],'n',len(g['u']),'min',g['y'].min(),'p1',np.percentile(g['y'],1),'center med',np.median(g['y'][np.abs(g['u'])<.01]),'oot',np.median(g['y'][np.abs(g['u'])>.06]))
k,r1,inc,f=.6147821,.17235656,np.radians(85.12068),.01845
for g in G:
    fd,fs=lm.model_flux(g['u'],r1,k,inc,f)
    fm=fd if g['typ']=='p' else fs
    print(g['sector'],g['typ'],'obs_min',round(g['y'].min(),3),'mod_min',round(fm.min(),3),'resid',round(np.std(g['y']-fm),4))
