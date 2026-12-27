import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import lc_model as lm
G=lm.load_for_fit(400.)
p=[0.6147821,0.17235656,np.radians(85.12068),0.01845]
# replicate profile_fit with per group diagnostics
k,r1,inc,f=p
allr=[]
for g in G:
    fd,fs=lm.model_flux(g['u'],r1,k,inc,f); fm=fd if g['typ']=='p' else fs
    A=np.c_[np.ones_like(g['u']),g['u'],fm]; q,*_=np.linalg.lstsq(A,g['y'],rcond=None); r=g['y']-A@q
    print(g['sector'],g['typ'],'q',np.round(q,3),'rms',round(r.std(),5),'min model',round(fm.min(),3))
    allr.append(r)
allr=np.concatenate(allr); print('overall rms',allr.std(),'len',len(allr))
print('std of profile_fit', np.std(lm.profile_fit(G,p)))
