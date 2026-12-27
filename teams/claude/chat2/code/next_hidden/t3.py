"""TESS eclipse clock against the slow orbit found by speeds + positions. No other clock is used."""
import sys;sys.path.insert(0,'/home/claude/rv/nh')
from t1 import *
import tclk
AU=sl.AU
def chunks(tic,P,ra,dec,D):
    sl.BY[tic]=dict(sl.BY.get(tic,{}),ra=ra,dec=dec,P_in=P);tclk.BY[tic]=sl.BY[tic];x=tclk.tess(tic,P,2600.,D=D);out=[]
    for s in sorted(set(x[:,3])):
        k=x[:,3]==s;y=x[k,1];r=y[0]+(y-y[0]+P*21600)%(P*43200)-P*21600;e=max(np.median(x[k,2]),1.4826*np.median(abs(r-np.median(r))) if k.sum()>2 else 0,np.std(r) if k.sum()>1 else 0)/np.sqrt(k.sum());out.append((x[k,0].mean(),np.median(r),max(e,3.),s))
    return np.array(out)
def wavefit(x,P,V,se,curve=False):
    """const + slope (+ bend) + A*V, times known only modulo half a lap. Slope is searched, seasons are unwrapped"""
    t,y,e=x[:,0],x[:,1],np.hypot(x[:,2],se);h=P*43200;T=np.ptp(t);best=(1e99,)
    G=np.linspace(-1,1,81)*h*2/T
    X=[np.ones(len(t)),(t-t.mean())/1000]+([((t-t.mean())/1000)**2] if curve else [])
    for s in G:
        for v0 in ([0] if V is None else [0,-1,1]):
            m=s*(t-t.mean())+(0 if V is None else v0*AMP*V);d=y-m;d=(d-d[0]+h/2)%h-h/2+d[0]+m
            A=np.c_[tuple(X)+(() if V is None else (V,))];c=np.linalg.lstsq(A/e[:,None],d/e,rcond=None)[0];r=(d-A@c)/e;q=r@r
            if q<best[0]-1e-9: best=(q,c,d,d-A@c)
    return best
AMP=300.
def wave(x,P,q,n=500,seed=2):
    """gain of the predicted wave over a steady clock, against invented orbits"""
    global AMP
    se=10.
    V=shape(x[:,0],*q)[1];f0=wavefit(x,P,None,se);f1=wavefit(x,P,V,se);rng=np.random.default_rng(seed);b=[]
    for _ in range(n):
        o=(np.exp(rng.uniform(np.log(300),np.log(12000))),rng.uniform(0,.8),rng.uniform(0,tau),rng.uniform(0,tau));b.append(wavefit(x,P,shape(x[:,0],*o)[1],se)[0])
    return dict(n=len(x),seasons=int(1+np.sum(np.diff(np.sort(x[:,0]))>120)),q0=float(f0[0]),q1=float(f1[0]),A=float(f1[1][-1]),rms0=float(np.std(f0[3])),rms1=float(np.std(f1[3])),better=float(np.mean(np.array(b)<=f1[0])))
L='/home/claude/rv/nh/tess/lc/'
def go(a):
    s,tic,P,ra,dec,p,K,lap=a
    try:
        q=(p[0]*1000,*p[1:4]);x=chunks(tic,P,ra,dec,L);w=wave(x,P,q,500);w['x']=x.tolist();w['size']=K*lap*86400/tau/299792.458;w['ratio']=-w['A']/w['size'];return s,w
    except Exception as e: return s,dict(fail=repr(e)[:150])
