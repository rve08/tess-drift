# Star B: can ANY screen that stands still on the sky (any brightness profile along any direction) make the two later fades?
import sys,time;sys.path.insert(0,'/root/work/code')
from dk_fit2 import *
from multiprocessing import Pool
f=Fit('B',['b']);ph=((f.t-1100.19)/240.452+.3)%1-.3;use=(np.abs(ph)>.03);CHB=S['CH']['B'];W=f.W*use
Dm=np.c_[tuple([(f.d.cam.values==c)*1. for c in f.cams]+[(f.lap==l)*1. for l in f.laps])]*W[:,None];pr=np.diag([1/.3]*len(f.cams)+[1/.06]*len(f.laps));Q0,_=np.linalg.qr(np.vstack([Dm,pr]));n0=len(pr);y0=np.r_[f.m*W,np.zeros(n0)];yy=y0-Q0@(Q0.T@y0)
def hat(x,kn):
    j=np.clip(np.searchsorted(kn,x)-1,0,len(kn)-2);u=np.clip((x-kn[j])/(kn[j+1]-kn[j]),0,1);B=np.zeros((len(x),len(kn)));i=np.arange(len(x));B[i,j]=1-u;B[i,j+1]+=u;return B
def screen(q,phi,nk=26,full=False):
    f.o.P=q[4];_,a1=f.o_eval(q);u,v,z=f.orbit(q,f.t);h=(u*np.cos(phi)+v*np.sin(phi))*a1;lo,hi=np.percentile(h,[.2,99.8]);kn=np.unique(np.r_[np.linspace(lo-.1,hi+.1,nk),hi-np.array([1,2,3,4.5,6.5]),lo+np.array([1,2,3,4.5,6.5])]);B=np.vstack([hat(h,kn)*W[:,None],np.zeros((n0,len(kn)))]);B-=Q0@(Q0.T@B);G=B.T@B+1e-3*np.eye(len(kn));s=np.linalg.solve(G,B.T@yy);c=((yy-B@s)**2).sum();return (c,kn,s,h) if full else c
def one(sd):
    r=np.random.default_rng(sd);out=[]
    for it in range(400):
        q=np.r_[CHB[r.integers(len(CHB)),:4],240.45,3.7]
        if it%2==0:e=r.uniform(0,.75);w=r.uniform(0,2*np.pi);q[:2]=np.sqrt(e)*np.cos(w),np.sqrt(e)*np.sin(w);q[2]=r.normal(0,.12)
        o=-2*f.o_eval(q)[0]
        for phi in np.r_[np.linspace(0,np.pi,9)[:-1],np.pi/2+np.array([-.2,-.1,-.05,.05,.1,.2])]:out.append((screen(q,phi),o,*q[:4],phi))
    return out
if __name__=='__main__':
    kn=np.linspace(-.3,.7,32);B=np.vstack([hat(ph,kn)*W[:,None],np.zeros((n0,len(kn)))]);B-=Q0@(Q0.T@B);s=np.linalg.solve(B.T@B+1e-3*np.eye(32),B.T@yy);print('no fade %.0f, free curve in phase %.0f, N %d'%((yy**2).sum(),((yy-B@s)**2).sum(),use.sum()),flush=True);t=time.time()
    with Pool(2) as P:b=pd.DataFrame(sum(P.map(one,range(4)),[]),columns=['light','orbit','h','k','cosi','Tc','phi'])
    b['e']=b.h**2+b.k**2;b['w']=np.degrees(np.arctan2(b.k,b.h))%360;b['tot']=b.light+b.orbit;b.to_pickle('/root/work/nob/dk_scan.pkl');print(time.time()-t);print(b.sort_values('light').head(5).round(3).to_string());print(b.sort_values('tot').head(5).round(3).to_string())
