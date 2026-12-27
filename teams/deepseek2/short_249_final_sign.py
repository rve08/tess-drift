import numpy as np,pandas as pd
import sys; sys.path.insert(0,'teams/deepseek2'); import short_asassn as sa
tic='249892331'; d=pd.read_csv('teams/deepseek2/cache/short/asassn_249892331.csv',comment='#',low_memory=False); d=d[(d.band=='g')&(d.detected==1)&d.mag.notna()&d.mag_err.notna()]; tref=(d.bjd.to_numpy()-2457000).mean()
oc=pd.read_csv('teams/deepseek2/short_249892331_ps.csv'); t=oc.t_p.to_numpy(); n=oc.nrep.to_numpy(float); y=oc.t_p.to_numpy(); Porb=sa.EPH[tic]['P']
Pout=189.9517168; w=2*np.pi/Pout; a=0.00222;b=-0.00203
# sign-corrected actual O-C in days: - (a cos + b sin)*Porb
mod=-(a*np.cos(w*(t-tref))+b*np.sin(w*(t-tref)))*Porb
print('mod (s)',np.round(mod*86400,0))
y2=y-mod; X=np.c_[np.ones(len(t)),n]; q,*_=np.linalg.lstsq(X,y2,rcond=None); res=(y2-X@q)*86400
print('resid after corrected ASAS delay rms %.1f'%res.std(),res)
q0,*_=np.linalg.lstsq(X,y,rcond=None); print('no delay rms %.1f'%((y-X@q0).std()*86400))
# scale fitted on TESS to sign-corrected shape
sh=-(np.cos(w*(t-tref))*a+np.sin(w*(t-tref))*b)
X=np.c_[np.ones(len(t)),n,sh]; q,*_=np.linalg.lstsq(X,y,rcond=None); res=(y-X@q)*86400; print('free scale on shape',q[2],'rms',res.std(),'expected scale Porb*86400?',Porb*86400)
