
import sys;sys.path.insert(0,'/home/claude/rv/tri');sys.path.insert(0,'/home/claude/rv');import tri,numpy as np,pickle,third as T3
from scipy.optimize import least_squares
import ctypes as CT
L=CT.CDLL('/home/claude/rv/bv/nbt.so')
for k_ in('setup','events','rvs','positions'): getattr(L,k_).argtypes=getattr(tri.L,k_).argtypes
L.tide.argtypes=[CT.c_double,CT.c_double];tri.L=L
D='/home/claude/rv/bv/';E=pickle.load(open(D+'ecl.pkl','rb'));tv,v,s=T3.rv(D+'EPOCH_PARAMETERS_RVS_SINGLE.csv')
A,B=[x[(x[:,2]*86400<80)&(x[:,1]>1000)] for x in(E['annular'],E['total'])];tt=np.r_[A[:,1],B[:,1]];sg=np.r_[np.ones(len(A)),-np.ones(len(B))];et=np.hypot(np.r_[A[:,2],B[:,2]],12/86400.);n=len(tt)
q=pickle.load(open(D+'s1.pkl','rb'))['q'];SV=2.;

N='mA mB mC P1 Tc1 h1 k1 i1 P2 Tc2 h2 k2 i2 dOm KT'.split();TR=2800.;tri.TREF=TR
sc=np.array([.5,.4,.5,3e-5,2e-3,.005,.005,.03,.1,1.,.03,.03,.1,.2,3.]);lb=np.array([2.,.5,.3,2.675,2799.,-.3,-.3,1.3,199,2700,-.9,-.9,.3,-3.2,0.]);ub=np.array([9,7,14,2.69,2802.5,.3,.3,1.58,207,2950,.9,.9,2.85,3.2,200.])
w=1/np.hypot(s,SV)
def model(p,h=.13):
    L.tide(p[14],2*np.pi/2.682)
    tri.setup(p[:14],tmin=-95.,tmax=3735.,h=h);o=tri.events([0]*n,[1]*n,tt,[.35]*n,sg);a,b=tri.rvs(tv,0),tri.rvs(tv,1);out=(p[0]*a+p[1]*b)/(p[0]+p[1]);X=np.c_[np.ones(len(tv)),a-out,out];z=np.linalg.lstsq(X*w[:,None],v*w,rcond=None)[0];return o,(X@z-v)*w,z
PR=lambda p:np.array([(p[0]-5.)/1.,(p[1]-2.7)/.7,(p[7]-1.449)/.05])
def res(p,trend=False,wt=1.,h=.13,full=False):
    o,rv_,z=model(p,h);d=(o[:,0]-tt)/et
    if trend: X=np.c_[np.ones(n),(tt-2600)/1000]/et[:,None];d=d-X@np.linalg.lstsq(X,d,rcond=None)[0]
    if full: return d,rv_,z,o
    return np.nan_to_num(np.concatenate([wt*np.clip(d,-3e3,3e3),rv_,PR(p),[min(z[1],0)*.3]]),nan=1e3)
def fixtrend(p):
    for _ in range(4):
        d=model(p)[0][:,0]-tt;k=abs(d)<.3;c=np.polyfit(((tt-TR)/p[3])[k],d[k],1);p=p.copy();p[3]-=c[0];p[4]-=c[1]
    return np.clip(p,lb+1e-6,ub-1e-6)
FLIP=False
def start(rng):
    P2=q[7];e=np.hypot(q[8],q[9]);SGN=-1 if FLIP else 1;w_=np.arctan2(SGN*q[9],SGN*q[8]);f=np.pi/2-w_;E_=2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(f/2));tc=q[10]+(E_-e*np.sin(E_))/2/np.pi*P2;tc+=round((2820-tc)/P2)*P2;P=2.682375;T1=1.3501+round((2800-1.35)/P)*P
    p=np.array([5+rng.normal()*.5,2.7+rng.normal()*.4,rng.uniform(2,7),P,T1,.01,rng.normal()*.03,1.449,P2+rng.normal()*.2,tc+rng.normal()*2,SGN*q[8]+rng.normal()*.05,SGN*q[9]+rng.normal()*.05,1.57+rng.normal()*.35,rng.normal()*.5,rng.uniform(2,25)]);return np.clip(p,lb+1e-5,ub-1e-5)
def solve(p,nf=(14,14,14,40)):
    free=[i for i in range(15) if i not in(3,4)];p=fixtrend(p)
    def g(u,wt): z=p.copy();z[free]=u;return res(z,True,wt)
    for wt,m in zip((.05,.3,1.),nf): r=least_squares(g,p[free],args=(wt,),x_scale=sc[free],bounds=(lb[free],ub[free]),loss='soft_l1',f_scale=3,max_nfev=m,diff_step=1e-6);p=p.copy();p[free]=r.x;p=fixtrend(p)
    return least_squares(res,p,x_scale=sc,bounds=(lb,ub),loss='soft_l1',f_scale=3,max_nfev=nf[3],diff_step=1e-6)
