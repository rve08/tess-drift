import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import short_asassn as sa
tic='249892331'; P=sa.EPH[tic]['P']; T0=sa.EPH[tic]['T0p']; Pout=189.9517168
g,v=sa.build_template(tic)
d=pd.read_csv('teams/deepseek2/cache/short/asassn_249892331.csv',comment='#',low_memory=False); d=d[(d.band=='g')&(d.detected==1)&d.mag.notna()&d.mag_err.notna()].copy(); d['t']=d.bjd-2457000
y=d.mag.to_numpy().copy(); y-=np.median(y); err=d.mag_err.to_numpy().copy(); t=d.t.to_numpy().copy(); tref=t.mean(); w=2*np.pi/Pout
def chi(a,b,phi0=0):
 delta=a*np.cos(w*(t-tref))+b*np.sin(w*(t-tref)); ph=((t-T0)/P+phi0+delta)%1; T=np.interp(ph,g,v,period=1.0); X=np.c_[np.ones_like(t),T]; ww=1/err; q,*_=np.linalg.lstsq(X*ww[:,None],y*ww,rcond=None); r=y-X@q; return np.sum((r/err)**2),r.std(),q
c0=chi(0,0)[0]; print('no modulation chi2',c0,'rms',chi(0,0)[1],chi(0,0)[2])
c1=chi(0.00222,-0.00203,0.00094); print('with fit chi2',c1[0],'rms',c1[1],c1[2],'delta',c0-c1[0])
# RV-predicted a,b in cycles for same basis tref
# RV fit v=A2 cos(wt)+B2 sin(wt)+gamma with t absolute; from file
# recompute quickly using stored values and convert to basis centered tref
A2=-8.72893937;B2=-27.83129516; C=299792.458
# v(t)=A2 cos(wt)+B2 sin(wt)=Pcos cos(w(t-tref))+Psin sin(w(t-tref))
Pcos=A2*np.cos(w*tref)+B2*np.sin(w*tref)
Psin=-A2*np.sin(w*tref)+B2*np.cos(w*tref)
# delay (days) if speeds pair: integral: (Pcos sin(w(t-tref)) - Psin cos(w(t-tref)))/(w C)? Let's derive: v=Pcos cosφ+Psin sinφ; OC=(1/wC)(Pcos sinφ - Psin cosφ)
# in cycles divide by P:
# a cos + b sin form: a= -Psin/(w C P); b= Pcos/(w C P)
a_pred=-Psin/(w*C*P); b_pred=Pcos/(w*C*P)
print('RV pred a,b (cycles)',a_pred,b_pred,'amp',np.hypot(a_pred,b_pred),'ASAS amp',np.hypot(0.00222,0.00203),'ratio',np.hypot(0.00222,0.00203)/np.hypot(a_pred,b_pred))
for sgn in [1,-1]:
 c=chi(sgn*a_pred,sgn*b_pred,0); print('fixed pred sign',sgn,'chi2',c[0],'rms',c[1])
