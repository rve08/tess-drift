import numpy as np,pandas as pd,sys
from scipy.optimize import least_squares
sys.path.insert(0,'teams/deepseek2'); import leads_oc_models as om
C=299792.458
tic='238878215'
d,t,oc,sig=om.get(tic,'QLP'); oc=oc*86400
rv=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv'); rv=rv[rv.rv_validity_flag.astype(str).str.lower()=='true']
tr=rv.obs_time_rv.to_numpy()-1802.5; v=rv.radial_velocity.to_numpy(); se=rv.radial_velocity_error.to_numpy()
tref=t.mean(); yr=(t-tref)/365.25; yrr=(tr-tref)/365.25
soc=np.full(len(t),15.0)
def Eof(t,P,e,tp):
 M=(2*np.pi*(t-tp)/P)%(2*np.pi); E=M.copy()
 for _ in range(40):
  dE=(E-e*np.sin(E)-M)/(1-e*np.cos(E)); E-=dE
  if np.max(np.abs(dE))<1e-13: break
 return E
def model(x):
 P,e,w,tp,A,c0,c1,gam=x
 E=Eof(t,P,e,tp); nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
 G=(1-e*e)/(1+e*np.cos(nu))*np.sin(nu+w)+e*np.sin(w)
 ocmod=c0+c1*yr+A*G
 Er=Eof(tr,P,e,tp); nur=2*np.arctan2(np.sqrt(1+e)*np.sin(Er/2),np.sqrt(1-e)*np.cos(Er/2))
 rvmod=gam+A*(2*np.pi/(P*86400))*C/np.sqrt(1-e*e)*(np.cos(nur+w)+e*np.cos(w))
 return ocmod,rvmod
def resid(x):
 omv,rmv=model(x); return np.r_[(oc-omv)/soc,(v-rmv)/se]
x0=[4199,0.05,np.radians(278),0,1417,467,-87.6,-6.17]
res=least_squares(resid,x0,bounds=([500,0,-10*np.pi,-1e5,0,-1e5,-1e4,-100],[50000,0.9,10*np.pi,1e5,1e5,1e5,1e4,100]),max_nfev=3000)
print('x',res.x,'cost',res.cost,'chi2',np.sum(res.fun**2))
J=res.jac; dof=len(res.fun)-len(x0); cov=np.linalg.inv(J.T@J)*np.sum(res.fun**2)/dof; print('se',np.sqrt(np.diag(cov)))
omv,rmv=model(res.x); print('rms oc',np.std(oc-omv),'rms rv',np.std(v-rmv))
# circular constrained e=0 fit for comparison
