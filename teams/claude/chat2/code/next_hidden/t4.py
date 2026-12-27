"""Gaia's own brightness as an eclipse clock: does the beat come early and late along the orbit from speeds + positions?"""
import sys;sys.path.insert(0,'/home/claude/rv/nh')
from t1 import *
import ctypes as ct
lib=ct.CDLL(D+'gclk.so');dp=np.ctypeslib.ndpointer(np.float64,flags='C')
lib.scan.argtypes=[ct.c_int,dp,dp,dp,dp,ct.c_int,dp,ct.c_int,dp,ct.c_int,dp,dp]
def scan(t,m,w,V,f,A,H):
    o=np.empty(len(A));b=np.empty(len(A));lib.scan(len(t),*[np.ascontiguousarray(x,float) for x in (t,m,w,V)],len(f),np.ascontiguousarray(f),len(A),np.ascontiguousarray(A),H,o,b);return o,b
def light(s):
    r=[(float(x['g_obs_time']),float(x['g_mag'])) for x in rd(s,KI[1]) if x['g_mag'] and x['g_obs_time']];return np.array(sorted(r)).T
def clock4(t,m,P,q,size,n=300,seed=5):
    """size: seconds expected if both weigh the same"""
    t0=t.mean();x=t-t0;T=np.ptp(t);k=np.isfinite(m);x,m,t=x[k],m[k]-np.median(m[k]),t[k]
    A=np.linspace(-1,1,121)*max(5*abs(size),2000.)/86400;A=np.clip(A,-.25*P,.25*P);A=np.unique(A);f=1/P+np.arange(-1.5,1.5001,.05)/T
    V=shape(t,*q)[1];s=.01;w=np.ones(len(x))/s**2;H=4;best=None
    for it in range(4):
        b=(1e99,)
        for h in (2,3,4,5,6,8):
            if 2*h+4>len(x)/3: continue
            o,_=scan(x,m,w,V,f,A,h);c=o.min();v=len(x)*np.log(max(c,1e-9)/len(x))+(2*h+3)*np.log(len(x))
            if v<b[0]: b=(v,h)
        H=b[1];o,fb=scan(x,m,w,V,f,A,H);i=int(np.argmin(o));ph=tau*fb[i]*(x-A[i]*V);X=np.c_[(np.ones(len(x)),)+tuple(g(k*ph) for k in range(1,H+1) for g in (np.cos,np.sin))];c=np.linalg.lstsq(X*np.sqrt(w)[:,None],m*np.sqrt(w),rcond=None)[0];r=m-X@c;s=max(.0015,1.4826*np.median(abs(r-np.median(r)))*np.sqrt(len(x)/max(1,len(x)-2*H-3)));w=1/s**2/(1+(r/s/3)**2)
    q0=scan(x,m,w,V,f,np.zeros(1),H)[0][0];o,fb=scan(x,m,w,V,f,A,H);i=int(np.argmin(o));red=o[i]/max(1,len(x)-2*H-3);rng=np.random.default_rng(seed);nb=[]
    # error of A from the curvature of the profile
    lo=[a for a,v in zip(A,o) if v<=o[i]+4*max(1,red)]
    for _ in range(n):
        qq=(np.exp(rng.uniform(np.log(300),np.log(12000))),rng.uniform(0,.8),rng.uniform(0,tau),rng.uniform(0,tau));nb.append(scan(x,m,w,shape(t,*qq)[1],f,A,H)[0].min())
    return dict(n=len(x),H=H,sd=float(s),gain=float((q0-o[i])/max(1,red)),A=float(A[i]*86400),Alo=float(min(lo)*86400),Ahi=float(max(lo)*86400),edge=bool(i in(0,len(A)-1)),ratio=float(-A[i]*86400/size),better=float(np.mean(np.array(nb)<=o[i])),P=float(1/fb[i]))
def gog(a):
    s,P,q,size=a
    try: t,m=light(s);return s,clock4(t,m,P,q,size)
    except Exception as e: return s,dict(fail=repr(e)[:150])
def known(tic):
    r=sl.BY[tic];S=Star(tic,clk=False);S.fit('SP');d=S.sizes(S.p,'SP');q=(S.p[0]*1000,*S.p[1:4]);z=np.load(sl.G+f"cache/slide/{r['gaia_dr4']}.npz")['a'];return tic,clock4(z[0],z[5],float(r['P_in']),q,d['K']*d['P']*86400/tau/299792.458)
