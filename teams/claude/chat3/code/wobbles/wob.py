import ctypes,numpy as np
from data import *
_l=ctypes.CDLL('./s.so');dp=np.ctypeslib.ndpointer(float,flags='C')
_l.run.argtypes=[ctypes.c_int,ctypes.c_int,dp,dp,dp,dp,dp,ctypes.c_int,ctypes.c_int,ctypes.c_ulonglong,ctypes.POINTER(ctypes.c_double),ctypes.POINTER(ctypes.c_int),dp,dp]
def line(t,y,e,typ):
    """residual against shared slope + own offset per eclipse type"""
    A=np.c_[(t-2700)/1000,typ==0,typ==1].astype(float);A=A[:,np.any(A!=0,0)];w=1/e
    c=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];r=y-A@c
    for _ in range(3):
        s=1.4826*np.median(np.abs(r/e));k=np.abs(r/e)<5*max(s,1);c=np.linalg.lstsq((A*w[:,None])[k],(y*w)[k],rcond=None)[0];r=y-A@c
    return r
def prepare():
    D=load();T={}
    for tic,v in D.items():
        if len(v)<4:continue
        T[tic]={}
        for k,m in v.items():
            q=sorted(m);T[tic][k]=dict(typ=np.array([0 if a=='p' else 1 for a,_ in q]),sec=np.array([b for _,b in q]),t=np.array([m[a][0] for a in q]),y=np.array([m[a][1] for a in q]),e=np.array([m[a][2] for a in q]))
    clock={}
    for it in range(3):                                   # sector clock per team from all unflagged stars
        for tic in T:
            for k,d in T[tic].items():
                y=d['y']-np.array([clock.get((k,s),0.) for s in d['sec']]);d['r']=line(d['t'],y,d['e'],d['typ'])
        for k in TEAMS:
            acc={}
            for tic in T:
                if tic in flag:continue
                d=T[tic][k]
                for s,r,e in zip(d['sec'],d['r'],d['e']):
                    if e<30:acc.setdefault(s,[]).append((r,e))
            for s,a in acc.items():
                if len(a)<8:continue
                a=np.array(a);o=np.argsort(a[:,0]);w=1/(a[o,1]**2+9);c=np.cumsum(w);clock[(k,s)]=clock.get((k,s),0.)+a[o,0][np.searchsorted(c,.5*c[-1])]
    return T,clock
def merge(Tk,teams=TEAMS,add=None):
    """team average per (type, sector): returns dict type -> (sector,t,y,e)"""
    out={}
    for j in(0,1):
        acc={}
        for k in teams:
            d=Tk[k];r=d['r'] if add is None else d['r']+add(d['t'])
            for s,t,y,e in zip(d['sec'][d['typ']==j],d['t'][d['typ']==j],r[d['typ']==j],d['e'][d['typ']==j]):acc.setdefault(s,[]).append((t,y,e))
        q=[s for s in sorted(acc) if len(acc[s])>=min(2,len(teams))]
        if q:
            f=lambda a:(np.average(a[:,0],weights=a[:,2]**-2),np.average(a[:,1],weights=a[:,2]**-2),a[:,2].min());out[j]=(np.array(q),*np.array([f(np.array(acc[s])) for s in q]).T)
    return out
def channels(m):
    p=dict(zip(m[0][0],zip(*m[0][1:]))) if 0 in m else {};s=dict(zip(m[1][0],zip(*m[1][1:]))) if 1 in m else {}
    S=[];Df=[]
    for q in sorted(set(p)|set(s)):
        a=[x[q] for x in(p,s) if q in x];w=np.array([x[2]**-2 for x in a]);S.append((np.dot(w,[x[0] for x in a])/w.sum(),np.dot(w,[x[1] for x in a])/w.sum(),w.sum()**-.5))
        if len(a)==2:Df.append((S[-1][0],(a[0][1]-a[1][1])/2,np.hypot(a[0][2],a[1][2])/2))
    return np.array(S),np.array(Df)
def jitter(t,y,e,np_=2):
    x=(t-2700)/1000;A=np.vander(x,np_)
    def c2(j):
        w=1/np.hypot(e,j);r=(y-A@np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0])*w;return r@r/(len(t)-np_)
    if c2(0)<=1:return 0.
    lo,hi=0.,5*np.std(y)+1
    for _ in range(40):
        m=.5*(lo+hi);lo,hi=(m,hi) if c2(m)>1 else (lo,m)
    return hi
class Tab:
    def __init__(s,t,Pmin=40.,Pmax=1500.):
        s.t=t;s.span=np.ptp(t);s.f=np.arange(1/Pmax,1/Pmin,1/(10*s.span));a=2*np.pi*s.f[:,None]*t[None];s.C=np.ascontiguousarray(np.cos(a));s.S=np.ascontiguousarray(np.sin(a));s.x=np.ascontiguousarray((t-2700)/1000)
    def run(s,y,e,nperm=0,seed=1,np_=2,j=None):
        j=jitter(s.t,y,e) if j is None else j;w=1/(e*e+j*j);z=ctypes.c_double();a=ctypes.c_int();zp=np.zeros(max(nperm,1));al=np.zeros(len(s.f))
        _l.run(len(y),len(s.f),s.x,s.C,s.S,np.ascontiguousarray(y),np.ascontiguousarray(w),np_,nperm,seed,ctypes.byref(z),ctypes.byref(a),zp,al)
        return z.value,s.f[a.value],zp[:nperm],al,j
def vec(t,y,e,f,np_=2):
    """sine amplitude vector (cos, sin) at frequency f with covariance"""
    x=(t-2700)/1000;A=np.c_[np.cos(2*np.pi*f*t),np.sin(2*np.pi*f*t),np.vander(x,np_)];w=1/e;B=A*w[:,None];c,_,rk,_=np.linalg.lstsq(B,y*w,rcond=None);V=np.linalg.pinv(B.T@B)
    r=(y-A@c)*w;dof=max(len(t)-2-np_,1);return c[:2],V[:2,:2]*max(1,r@r/dof)
