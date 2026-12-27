import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
from scipy.optimize import least_squares
import short_asassn as sa
tic='249892331'; P=sa.EPH[tic]['P']; T0=sa.EPH[tic]['T0p']
g,v=sa.build_template(tic)
d=pd.read_csv('teams/deepseek2/cache/short/asassn_249892331.csv',comment='#',low_memory=False); d=d[(d.band=='g')&(d.detected==1)&d.mag.notna()&d.mag_err.notna()].copy(); d['t']=d.bjd-2457000
y=d.mag.to_numpy().copy(); y-=np.median(y); err=d.mag_err.to_numpy().copy(); t=d.t.to_numpy().copy(); tref=t.mean()
def chi_for(th,Pout):
 a,b,phi0=th; w=2*np.pi/Pout
 delta=a*np.cos(w*(t-tref))+b*np.sin(w*(t-tref)); ph=((t-T0)/P+phi0+delta)%1; T=np.interp(ph,g,v,period=1.0); X=np.c_[np.ones_like(t),T]; ww=1/err
 q,*_=np.linalg.lstsq(X*ww[:,None],y*ww,rcond=None); r=y-X@q; return np.sum((r/err)**2)
# baseline chi with no mod
base=chi_for([0,0,0],190)
print('baseline',base)
x=[0.00222,-0.00203,0.00094]; res=[]
for Pout in np.linspace(170,220,101):
 r=least_squares(lambda th: np.sqrt(chi_for(th,Pout))*0+ (lambda rr: rr)( (lambda a,b,phi0: None)(*th) ) if False else (lambda th: None)(th),x) if False else None
 # simple optimize via least_squares on residual function
 def resid(th):
  a,b,phi0=th; w=2*np.pi/Pout; delta=a*np.cos(w*(t-tref))+b*np.sin(w*(t-tref)); ph=((t-T0)/P+phi0+delta)%1; T=np.interp(ph,g,v,period=1.0); X=np.c_[np.ones_like(t),T]; ww=1/err; q,*_=np.linalg.lstsq(X*ww[:,None],y*ww,rcond=None); return (y-X@q)/err
 rr=least_squares(resid,x,max_nfev=100)
 x=rr.x; res.append((np.sum(rr.fun**2),Pout,*rr.x))
res.sort(key=lambda z:z[0])
for z in res[:15]: print('P %.2f chi2 %.0f amp %.5f phase %.5f'%(z[1],z[0],np.hypot(z[2],z[3]),z[4]))
print('RV best 189.95; chi at that? stored')
