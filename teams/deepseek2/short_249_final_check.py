import numpy as np,pandas as pd
import sys; sys.path.insert(0,'teams/deepseek2'); import short_asassn as sa
tic='249892331'; Porb=sa.EPH[tic]['P']; d=pd.read_csv('teams/deepseek2/cache/short/asassn_249892331.csv',comment='#',low_memory=False); d=d[(d.band=='g')&(d.detected==1)&d.mag.notna()&d.mag_err.notna()]; tref=(d.bjd.to_numpy()-2457000).mean()
oc=pd.read_csv('teams/deepseek2/short_249892331_ps.csv'); t=oc.t_p.to_numpy(); n=oc.nrep.to_numpy(float); y=oc.t_p.to_numpy(); Pout=189.58; a=0.0022007;b=-0.0020878
w=2*np.pi/Pout; mod=-(a*np.cos(w*(t-tref))+b*np.sin(w*(t-tref)))*Porb
y2=y-mod; X=np.c_[np.ones(len(t)),n]; q,*_=np.linalg.lstsq(X,y2,rcond=None); print('resid rms',(y2-X@q).std()*86400,'q',q)
