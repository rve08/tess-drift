import sys;sys.path.insert(0,'code')
import numpy as np,pickle,ctypes,time
from scipy.optimize import least_squares
lib=ctypes.CDLL('./code/tb.so');dp=np.ctypeslib.ndpointer(np.float64);ip=np.ctypeslib.ndpointer(np.int32);lib.run.argtypes=[dp,ctypes.c_double,ctypes.c_double,ctypes.c_double,ctypes.c_double,ctypes.c_int,ip,dp,dp,dp];lib.run.restype=ctypes.c_int
E=pickle.load(open('out/s219_times.pkl','rb'));X=pickle.load(open('out/s219_extra.pkl','rb'))
B1=np.array(sorted([(r[2],r[3]) for r in E['B1']]+X['B1']));B2=np.array(sorted([(r[2],r[3]) for r in E['B2']]+X['B2']))
FL=.0010;tB1,eB1=B1[:,0],np.hypot(B1[:,1],FL);tB2,eB2=B2[:,0],np.hypot(B2[:,1],FL)
A=[]
for k in('A1','A2'):
    e=E[k];
    for s in(24,25,50,51,77,78):
        i=e[:,0]==s
        if i.sum()<2:continue
        # one mean time per half sector
        n=e[i,1];t=e[i,2];g=np.median(np.diff(t)) if 0 else 0
        for h in np.array_split(np.argsort(t),2 if i.sum()>=6 else 1):A.append((0 if k=='A1' else 1,n[h].mean(),np.average(t[h],weights=1/np.hypot(e[i,3][h],3e-4)**2) if 0 else t[h].mean(),max(np.sqrt((np.hypot(e[i,3][h],3e-4)**2).sum())/len(h),2e-4)))
A=np.array(A);kA,nA,tA,eA=A.T
T0=2700.;N1='m1 m2 mA P h k L i1 lnPo ho ko lo io Om gA'.split()
def par(q):
    m1,m2,mA,P,h,k,L,i1,lP,ho,ko,lo,io,Om,gA=q;e=np.hypot(h,k);w=np.arctan2(h,k);eo=np.hypot(ho,ko);wo=np.arctan2(ho,ko);return np.array([m1,m2,mA,P,e,w,L-w,np.radians(i1),0.,np.exp(lP),eo,wo,lo-wo,np.radians(io),np.radians(Om)],float)
_ty=np.zeros(600,np.int32);_t=np.zeros(600);_i=np.zeros(600);_d=np.zeros(600)
def sim(q,h=1/24.):
    p=par(q);n=lib.run(p,T0,1950.,3455.,h,600,_ty,_t,_i,_d);return _ty[:n].copy(),_t[:n].copy(),p,_i[:n].copy(),_d[:n].copy()
def kepv(t,P,e,Tp):
    m=np.mod((t-Tp)/P*2*np.pi+np.pi,2*np.pi)-np.pi;E_=m+e*np.sin(m)
    for _ in range(40):E_-=(E_-e*np.sin(E_)-m)/(1-e*np.cos(E_))
    return 2*np.arctan2(np.sqrt(1+e)*np.sin(E_/2),np.sqrt(1-e)*np.cos(E_/2)),m
def resA(q,p):
    m1,m2,mA=p[:3];Po,eo,wo,M0,io=p[9:14];mB=m1+m2;Mt=mB+mA;a=(2.9591220828559110e-4*Mt*(Po/2/np.pi)**2)**(1/3);v,l=kepv(tA,Po,eo,T0-M0*Po/2/np.pi);z=a*mB/Mt*(1-eo*eo)/(1+eo*np.cos(v))*np.sin(v+wo)*np.sin(io)
    d=z/173.14463+q[14]*2.71785**2/2/np.pi/Po*(mB/Mt)*(1-eo*eo)**-1.5*(v-l+eo*np.sin(v));W=1/eA;Bm=np.stack([kA==0,kA==1,(nA-300)/300],1)*W[:,None];y=(tA-d-1959.70-2.717848*nA)*W;c=np.linalg.lstsq(Bm,y,rcond=None)[0];return y-Bm@c
NE=2*(len(tB1)+len(tB2))
def res(q,full=False,h=1/24.):
    e=np.hypot(q[4],q[5]);eo=np.hypot(q[9],q[10]);nn=len(tB1)+len(tB2)+len(tA)
    if e>.8 or eo>.95:return np.full(nn+3+NE,1e3*(1+max(e-.8,0)+max(eo-.95,0)))
    ty,t,p,inc,dm=sim(q,h);a,b=t[ty==0],t[ty==1]
    if len(a)<60 or len(b)<60 or not np.isfinite(t).all():return np.full(nn+3+NE,1e3)
    # event 0/1 -> which is the main eclipse? body 1 in front at type 0; masses are free so fix: type 0 = main
    f=lambda x,o,e:np.clip((o-x[np.argmin(abs(o[:,None]-x[None,:]),1)])/e,-400,400);r1,r2=f(a,tB1,eB1),f(b,tB2,eB2)
    # the orbits must stay eclipsing roughly: projected distance at eclipse below 0.03 AU
    ma,mb=dm[ty==0]*215.032,dm[ty==1]*215.032;ma,mb=ma[np.argmin(abs(tB1[:,None]-a[None,:]),1)],mb[np.argmin(abs(tB2[:,None]-b[None,:]),1)]
    ecl=np.r_[np.maximum(ma-1.2,0)/.15,np.maximum(mb-1.2,0)/.15,(np.minimum(ma,9)**2-np.mean(np.minimum(ma,9)**2))/.2,(np.minimum(mb,9)**2-np.mean(np.minimum(mb,9)**2))/.5];ecl=np.clip(ecl,-60,60)
    R=[r1,r2,resA(q,p),ecl,np.array([(q[0]-1.1)/.5,(q[1]-.9)/.5,(q[2]-2.)/1.])];return R if full else np.concatenate(R)
lo=np.array([.4,.3,.8,14.8,-.6,-.6,-50,80,np.log(90),-.93,-.93,-50,20,-400,-.5]);hi=np.array([3,3,6,15.1,.6,.6,50,100,np.log(1100),.93,.93,50,160,400,1.]);xs=np.array([.2,.2,.3,.01,.03,.03,.02,1,.02,.1,.1,.2,10,20,.3])
def start(rng,Po):
    P=14.976;h,k=rng.normal(0,.12),rng.normal(-.02,.02);e=np.hypot(h,k);w=np.arctan2(h,k)
    # type 0 at conjunction: put main eclipse at 2676.59; try both conjunctions
    q=np.array([1.1,.9,rng.uniform(1.4,2.8),P,h,k,0,90,np.log(Po),0,0,rng.uniform(-np.pi,np.pi),rng.uniform(75,105),rng.normal(0,12)+rng.choice([0,180]),.5]);eo=rng.uniform(.05,.7);wo=rng.uniform(-np.pi,np.pi);q[9],q[10]=eo*np.sin(wo),eo*np.cos(wo)
    for _ in range(3):
        ty,t,p,_a,_b=sim(q);a=t[ty==0]
        if len(a)<5:return q
        x=a[np.argmin(abs(a-2676.5908))];q[6]+=(x-2676.5908)/P*2*np.pi
    # mean period from first and last
    return q
def fit(q,fixP=None,nfev=40):
    l,h_=lo.copy(),hi.copy()
    if fixP:l[8],h_[8]=np.log(fixP)-.006,np.log(fixP)+.006
    q=np.clip(q,l+1e-9,h_-1e-9);b=None
    for sc,n in((1.,nfev),):
        r=least_squares(res,q,bounds=(l,h_),x_scale=xs,max_nfev=n,loss='soft_l1',f_scale=5.,diff_step=1e-6);q=r.x
    return r
