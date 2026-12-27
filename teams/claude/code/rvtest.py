# Predict 2013-2016 velocities of LP 107-25 from the 2019-2024 TESS eclipse timings only. Data: Irwin et al. 2018, Table 3.
import sys,numpy as np;sys.path.insert(0,'claude');import ltte as L
from scipy.optimize import least_squares
RV=np.array([[6560.6761,33.524,-124.200,-9.361],[6573.7180,-40.958,94.424,-14.312],[6574.7155,22.625,-87.527,-14.641],[6575.7592,25.449,-90.200,-14.774],[6576.7053,-43.197,103.919,-15.159],[6578.6669,35.967,-121.785,-16.004],[7583.9030,38.591,-119.870,-22.153]])
M1,M2=.430,.1518;MAB=M1+M2;c=299792.458
tr=RV[:,0]-7000;vab=(M1*RV[:,1]+M2*RV[:,2])/MAB;eab=np.hypot(M1*1.6,M2*2.5)/MAB;v3=RV[:,3];e3=1.6
t,y,e,s=L.load(427240420,'ps');w=1/np.hypot(e,5)
def vel(tt,P,ec,tau,b):
    h=.05;f=lambda x:L.base(x,P,ec,tau)[0]*b[-2]+L.base(x,P,ec,tau)[1]*b[-1]
    return c*(f(tt+h)-f(tt-h))/(2*h*86400)
def fit(y,p0=(322.4,.31,None)):
    best=None
    for ph in (np.arange(0,1,.2) if p0[2] is None else [None]):
        r=least_squares(lambda p:L.sol(t,y,w,s,*p)[0],[p0[0],p0[1],1700+ph*322 if ph is not None else p0[2]],bounds=([300,0,0],[345,.85,3000]),x_scale=[1,.05,10])
        if best is None or r.cost<best.cost:best=r
    return best.x,L.sol(t,y,w,s,*best.x)[2]
p,b=fit(y);K=np.hypot(b[-1],b[-2])
print('timing-only fit: P=%.2f d e=%.3f a_AB sin i=%.1f lt-s; K_AB=%.2f km/s'%(p[0],p[1],K,2*np.pi*K*c/(p[0]*86400*np.sqrt(1-p[1]**2))))
rng=np.random.default_rng(1);mod=y-L.sol(t,y,w,s,*p)[0]/w;B=[]
for _ in range(300):
    pp,bb=fit(mod+rng.normal(size=len(y))/w,(p[0],p[1],p[2]));B.append((*pp,np.hypot(bb[-1],bb[-2]),*vel(tr,*pp,bb)))
B=np.array(B);print('errors: P +-%.2f  e +-%.3f  K +-%.1f'%tuple(B[:,[0,1,3]].std(0)))
va=vel(tr,*p,b);sv=B[:,4:].std(0)
print('\n BTJD   v_AB measured | predicted shape(+-)  | v3 measured');[print('%7.1f %8.2f %12.2f (%.2f) %12.2f'%z) for z in zip(tr,vab,va,sv,v3)]
def lin(obs,pred,err,spred,free_scale):
    ww=1/err;M=np.c_[np.ones(7),pred] if free_scale else np.ones((7,1));yy=obs if free_scale else obs-pred;q,*_=np.linalg.lstsq(M*ww,yy*ww,rcond=None);C=np.linalg.inv((M*ww).T@(M*ww));return q,np.sqrt(np.diag(C)),(((yy-M@q)*ww)**2).sum()
con=lambda o,er:(((o-o.mean())/er)**2).sum()
q,dq,x=lin(vab,va,eab,sv,False);print('\nbinary: constant velocity chi2=%.1f (6 dof) | timing prediction, only gamma free chi2=%.1f (6 dof), gamma=%.2f'%(con(vab,eab),x,q[0]))
q,dq,x=lin(v3,va,e3,sv,True);r=-q[1];print('third star: constant chi2=%.1f (6 dof) | -ratio x predicted curve chi2=%.1f (5 dof): ratio K3/K_AB=%.2f+-%.2f gamma=%.2f'%(con(v3,e3),x,r,dq[1],q[0]))
m3=MAB/r;f=(K*.00200399)**3/(p[0]/365.25)**2
from scipy.optimize import brentq
mmin=brentq(lambda m:m**3/(MAB+m)**2-f,1e-3,5);print('m3 from velocity ratio = %.3f Msun; minimum m3 from timing alone = %.3f'%(m3,mmin))
# chance check: how often does a wrong outer phase do as well?
off=np.arange(0,p[0],2.);X=np.array([[lin(vab,vel(tr+o,*p,b),eab,0,False)[2],*(lambda z:(z[2] if z[0][1]<0 else 999,))(lin(v3,vel(tr+o,*p,b),e3,0,True))] for o in off]);T=X.sum(1);print('joint chi2 at the predicted phase %.1f; best over all phases %.1f at offset %.0f d; fraction of phases as good: %.3f'%(T[0],T.min(),off[T.argmin()],(T<=T[0]).mean()))
