import numpy as np,pandas as pd
from scipy.optimize import least_squares
tic='249892331'; C=299792.458
d=pd.read_csv(f'teams/deepseek2/cache/leads/short_{tic}_RVS.csv'); t=d.obs_time_rv.to_numpy()-1802.5; v=d.radial_velocity.to_numpy(); se=d.radial_velocity_error.to_numpy(); Pin=3.0162017
tm=t.mean()
def resid(x):
 Pout,A1,B1,A2,B2,gam=x
 return (v-(gam+A1*np.cos(2*np.pi*t/Pin)+B1*np.sin(2*np.pi*t/Pin)+A2*np.cos(2*np.pi*t/Pout)+B2*np.sin(2*np.pi*t/Pout)))/se
res=least_squares(resid,[190,2,2,-20,20,-20],bounds=([100,-100,-100,-100,-100,-200],[400,100,100,100,100,200]),max_nfev=2000)
print('goog fit all:',res.x,'chi2',np.sum(res.fun**2),'rms',np.std(res.fun*se))
P=res.x[0]; A2=res.x[3]; B2=res.x[4]; K=np.hypot(A2,B2); print('Pout %.3f Kout %.1f Kin %.1f'%(P,K,np.hypot(res.x[1],res.x[2])))
J=res.jac; cov=np.linalg.inv(J.T@J)*np.sum(res.fun**2)/(len(v)-6); print('se',np.sqrt(np.diag(cov)))
# predicted TESS delay if RV is the pair: v=K cos(wt+phi). Let a=A2, b=B2.
# OC derivative = v/c => OC=(1/wc)*(A2 sin(wt)-B2 cos(wt)) with w=2pi/P.
oc=pd.read_csv(f'teams/deepseek2/short_{tic}_ps.csv')
tp=oc.t_p.to_numpy(); ts=oc.t_s.to_numpy(); tt=np.r_[tp,ts]; typ=np.r_[np.zeros(len(tp)),np.ones(len(ts))]
w=2*np.pi/P; pred=(1/(w*C*86400))* (A2*np.sin(w*tt)-B2*np.cos(w*tt))*86400 # days
# fit shared linear ephem separately plus scale
tmeas=np.r_[tp,ts]; nn=np.r_[oc.nrep,oc.nrep].astype(float)
X=np.c_[np.ones(len(tt)),typ,nn,pred]
q,*_=np.linalg.lstsq(X,tmeas,rcond=None); r=(tmeas-X@q)*86400
print('fit TESS O-C vs RV-predicted delay: scale %.3f, rms %.1f s, q %s'%(q[3],r.std(),np.round(q,5)))
# refit with separate linear ephemeris (two offsets etc) as above; print TESS oc relative to fit without pred
X0=np.c_[np.ones(len(tt)),typ,nn];q0,*_=np.linalg.lstsq(X0,tmeas,rcond=None);r0=(tmeas-X0@q0)*86400
print('TESS O-C vs linear rms %.1f s, vals %s'%(r0.std(),np.round(r0,1)))
# if rv is third star, scale=-Mpair/M3; report magnitude
