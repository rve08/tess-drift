import numpy as np,pandas as pd
import sys; sys.path.insert(0,'teams/deepseek2'); import short_asassn as sa
tic='249892331'; d=pd.read_csv('teams/deepseek2/cache/short/asassn_249892331.csv',comment='#',low_memory=False); d=d[(d.band=='g')&(d.detected==1)&d.mag.notna()&d.mag_err.notna()].copy(); t_ass=d.bjd.to_numpy()-2457000; tref=t_ass.mean(); print('tref',tref)
oc=pd.read_csv('teams/deepseek2/short_249892331_ps.csv'); t=oc.t_p.to_numpy(); n=oc.nrep.to_numpy(float); y=oc.t_p.to_numpy(); Porb=sa.EPH[tic]['P']
for Pout,a,b,phi0 in [(189.9517168,0.00222,-0.00203,0.00094),(189.5,0.00222,-0.00203,0.00094),(189.5,0.0022,-0.0020,0.00095)]:
 w=2*np.pi/Pout; delay=phi0+a*np.cos(w*(t-tref))+b*np.sin(w*(t-tref)); y2=y-delay*Porb; X=np.c_[np.ones(len(t)),n]; q,*_=np.linalg.lstsq(X,y2,rcond=None); res=(y2-X@q)*86400
 print('Pout',Pout,'delay at tess sec',np.round(delay*Porb*86400,0),'resid after delay rms %.1f'%res.std(),'res',np.round(res,1))
 q0,*_=np.linalg.lstsq(X,y,rcond=None); print('  no delay rms %.1f'%((y-X@q0).std()*86400))
