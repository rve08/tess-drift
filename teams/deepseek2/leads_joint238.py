import numpy as np,pandas as pd,sys
from scipy.optimize import least_squares
sys.path.insert(0,'teams/deepseek2'); import leads_oc_models as om
C=299792.458
tic='238878215'
d,t,oc,sig=om.get(tic,'QLP'); oc=oc*86400
rv=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv'); rv=rv[rv.rv_validity_flag.astype(str).str.lower()=='true']
tr=rv.obs_time_rv.to_numpy()-1802.5; v=rv.radial_velocity.to_numpy(); se=rv.radial_velocity_error.to_numpy()
tref=t.mean(); yr=(t-tref)/365.25; yrv=(tr-tref)/365.25
# weights: use O-C rms from sine fit ~15 s; formal errors maybe 5-7; use 15 to be honest.
soc=np.full(len(t),15.0)
def resid(x):
    P,A,B,c0,c1,gam,s = x
    th=2*np.pi*(t-tref)/P; thr=2*np.pi*(tr-tref)/P
    moc=c0+c1*yr+A*np.cos(th)+B*np.sin(th)
    # RV from derivative wrt time: use yr derivative; A sec, C km/s
    mrv=gam+s*(2*np.pi/(P*86400))*C*(-A*np.sin(thr)+B*np.cos(thr))
    return np.r_[(oc-moc)/soc,(v-mrv)/se]
x0=[3787,1262,0,0,0,-4,-1]
res=least_squares(resid,x0,bounds=([100,-1e5,-1e5,-1e4,-1e4,-100,-5],[100000,1e5,1e5,1e4,1e4,100,5]),max_nfev=2000,loss='soft_l1',f_scale=2)
print('fit',res.x,'cost',res.cost,'nfev',res.nfev)
J=res.jac; cov=np.linalg.inv(J.T@J)*(2*res.cost/(len(res.fun)-len(x0)))
print('se',np.sqrt(np.diag(cov)))
print('chi2',np.sum(res.fun**2),'n',len(res.fun),'rms OC',np.std(res.fun[:len(t)]*soc),'rms RV',np.std(res.fun[len(t):]*se))
# fit w/o scale free (s=-1 fixed) to compare
