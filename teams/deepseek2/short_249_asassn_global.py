import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
from scipy.optimize import least_squares
import short_asassn as sa
tic='249892331'; P=sa.EPH[tic]['P']; T0=sa.EPH[tic]['T0p']; Pout=189.9517168
g,v=sa.build_template(tic)
d=pd.read_csv('teams/deepseek2/cache/short/asassn_249892331.csv',comment='#',low_memory=False)
d=d[(d.band=='g')&(d.detected==1)&d.mag.notna()&d.mag_err.notna()].copy(); d['t']=d.bjd-2457000
# use mag error; clip extreme mags? print stats
y=d.mag.to_numpy().copy(); y-=np.median(y); err=d.mag_err.to_numpy().copy(); t=d.t.to_numpy().copy()
print('n',len(t),'mag range',y.min(),y.max(),'err med',np.median(err))
tref=t.mean(); w=2*np.pi/Pout
def resid(th):
 a,b,phi0=th
 delta=a*np.cos(w*(t-tref))+b*np.sin(w*(t-tref))
 ph=((t-T0)/P + phi0 + delta)%1
 T=np.interp(ph,g,v,period=1.0)
 X=np.c_[np.ones_like(t),T]; ww=1/err
 q,*_=np.linalg.lstsq(X*ww[:,None],y*ww,rcond=None); r=y-X@q
 return r/err
# grid initial amplitudes/sign; use least_squares from several starts
for x0 in ([0,0,0],[0.001,0,0],[0.005,0,0],[0,0.001,0],[0,0.005,0],[0.005,0.005,0],[-0.001,0,0],[-0.005,0,0]):
  res=least_squares(resid,x0,max_nfev=500)
  print('start',x0,'->',np.round(res.x,5),'cost',res.cost,'chi2',np.sum(res.fun**2),'rms',np.std(res.fun*err))

