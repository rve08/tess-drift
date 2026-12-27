import numpy as np,pandas as pd,sys
sys.path.insert(0,'teams/deepseek2'); import leads_oc_models as om
tic='76748236'; d,t,oc,sig=om.get(tic,'QLP'); oc=oc*86400; tm=t.mean(); yr=(t-tm)/365.25
def chi(P):
 th=2*np.pi*(t-tm)/P; X=np.c_[np.ones_like(t),yr,np.cos(th),np.sin(th)]; q,*_=np.linalg.lstsq(X,oc,rcond=None); r=oc-X@q; return np.sum(r*r),r.std(),np.hypot(q[2],q[3]),q
for P in [1000,1500,2000,2445,2800,3000,3500,4000,5000,6000,8000,10000,20000,60000]:
 c=chi(P); print('P %6d rms %.1f amp %.1f'%(P,c[1],c[2]))
# linear only
X=np.c_[np.ones_like(t),yr];q,*_=np.linalg.lstsq(X,oc,rcond=None);print('linear rms',(oc-X@q).std())
# quadratic
X=np.c_[np.ones_like(t),yr,yr*yr];q,*_=np.linalg.lstsq(X,oc,rcond=None);print('quad rms',(oc-X@q).std())
