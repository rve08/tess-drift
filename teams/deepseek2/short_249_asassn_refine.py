import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
from scipy.optimize import least_squares
import short_asassn as sa
tic='249892331'; P=sa.EPH[tic]['P']; T0=sa.EPH[tic]['T0p']; g,v=sa.build_template(tic)
d=pd.read_csv('teams/deepseek2/cache/short/asassn_249892331.csv',comment='#',low_memory=False); d=d[(d.band=='g')&(d.detected==1)&d.mag.notna()&d.mag_err.notna()].copy(); d['t']=d.bjd-2457000
y=d.mag.to_numpy().copy(); y-=np.median(y); err=d.mag_err.to_numpy().copy(); t=d.t.to_numpy().copy(); tref=t.mean()
def resid(theta):
 Pout,a,b,phi0=theta; w=2*np.pi/Pout; delta=a*np.cos(w*(t-tref))+b*np.sin(w*(t-tref)); ph=((t-T0)/P+phi0+delta)%1; T=np.interp(ph,g,v,period=1.0); X=np.c_[np.ones_like(t),T]; ww=1/err; q,*_=np.linalg.lstsq(X*ww[:,None],y*ww,rcond=None); return (y-X@q)/err
res=least_squares(resid,[189.5,0.00222,-0.00203,0.00094],bounds=([150,-1, -1, -1],[250,1,1,1]),max_nfev=1000)
print('res',res.x,'chi2',np.sum(res.fun**2),'cost',res.cost)
J=res.jac; dof=len(t)-4-2; # 2 linear nuisance; approximate
cov=np.linalg.inv(J.T@J)*np.sum(res.fun**2)/dof
print('se',np.sqrt(np.diag(cov)))
# baseline
print('baseline chi2',np.sum(resid([189.5,0,0,0])**2),'no-mod with phi fit?', np.sum(resid([189.5,0,0,0.00094])**2))
