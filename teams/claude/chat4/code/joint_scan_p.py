# Which outer periods fit? Times alone, velocities alone, both (Gaia must see the pair move exactly as the times say, scale 1, or with free scale).
import sys
from orb import *
from scipy.optimize import minimize
JP,JS,JV=4.,10.,5.
def wls(D,Y,w):
    N=np.einsum('...mi,m,...mj->...ij',D,w,D); b=np.einsum('...mi,m,m->...i',D,w,Y); c=np.linalg.solve(N+1e-12*np.eye(N.shape[-1])*np.trace(N,axis1=-2,axis2=-1)[...,None,None],b[...,None])[...,0]
    return c,(w*(Y-np.einsum('...mi,...i->...m',D,c))**2).sum(-1)
def Dt(X,Y,m): o=np.ones_like(X); return np.stack([o,np.broadcast_to((t[m]-TM)/1000,X.shape),np.broadcast_to(ty[m]*1.,X.shape),X,Y],-1)
def setup(mt,mv,oc=0):
    ph=2*np.pi*(tv[mv]-oc/86400-T0['p'])/PIN['p']; return np.stack([np.ones(mv.sum()),np.sin(ph),np.cos(ph)],-1)
def scan(mode,mt,mv,Pmin=150,Pmax=3000,ov=.12,es=np.arange(0,.86,.1),nph=20):
    Tsp=max(t[mt].max(),tv[mv].max())-min(t[mt].min(),tv[mv].min()) if mode=='both' else np.ptp(t[mt]) if mode=='t' else np.ptp(tv[mv])
    f=np.arange(1/Pmax,1/Pmin,ov/Tsp); wt=1/(e0[mt]**2+np.where(ty[mt],JS,JP)**2); wv=1/(ev[mv]**2+JV**2); I=setup(mt,mv); out=[]
    for e in es:
        for p in (np.arange(nph)/nph if e>0 else [0]):
            P=(1/f)[:,None]; Tp=TM+p*P
            if mode in('t','both'): X,Y,_,_=Lb(t[mt][None],P,e,Tp); D1=Dt(X,Y,mt)
            if mode in('v','both'): _,_,dX,dY=Lb(tv[mv][None],P,e,Tp); D2=np.concatenate([np.broadcast_to(I,dX.shape+(3,)),dX[...,None],dY[...,None]],-1)
            if mode=='t': c,x=wls(D1,y[mt],wt)
            elif mode=='v': c,x=wls(D2,v[mv],wv)
            else:
                nt,nv=mt.sum(),mv.sum(); D=np.zeros((len(f),nt+nv,8)); D[:,:nt,0:3]=D1[...,:3]; D[:,:nt,6:8]=D1[...,3:]; D[:,nt:,3:6]=D2[...,:3]; D[:,nt:,6:8]=D2[...,3:]
                c,x=wls(D,np.r_[y[mt],v[mv]],np.r_[wt,wv])
            out.append(np.c_[x,1/f,np.full(len(f),e),TM+p/f])
    O=np.concatenate(out); return O
def refine(mode,mt,mv,q0,emax=.9,H=1,scale=None,Pfix=None,jit=None,extra=None):
    """q=(P,h,k,phase[,scale]); returns chi2, parameters, coefficients"""
    jp,js,jv=jit or (JP,JS,JV); wt=1/np.sqrt(e0[mt]**2+np.where(ty[mt],js,jp)**2); wv=1/np.sqrt(ev[mv]**2+jv**2)
    def f(z,full=False):
        q=np.r_[Pfix,z] if Pfix else z
        P,e,ph=q[0],q[1],q[2]; e=min(max(e,0),emax); Tp=TM+ph*P; cur=np.zeros(8); res=None
        X,Y,_,_=Lb(t[mt],P,e,Tp); D1=Dt(X[None],Y[None],mt)[0]
        _,_,dX,dY=Lb(tv[mv],P,e,Tp); Xv,Yv,_,_=Lb(tv[mv],P,e,Tp); L=np.zeros(mv.sum())
        for it in range(3 if mode!='t' else 1):
            I=setup(mt,mv,L); 
            if H==2: ph2=2*np.pi*(tv[mv]-L/86400-T0['p'])/PIN['p']; I=np.c_[I,np.sin(2*ph2),np.cos(2*ph2)]
            if extra is not None: I=np.c_[I,extra[mv]]
            k=I.shape[1]; sc=1. if scale is None else q[3]
            if mode=='t': D=D1; Yy=y[mt]; w=wt
            elif mode=='v': D=np.c_[I,dX,dY]; Yy=v[mv]; w=wv
            else:
                D=np.zeros((mt.sum()+mv.sum(),3+k+2)); D[:mt.sum(),:3]=D1[:,:3]; D[:mt.sum(),-2:]=D1[:,3:]; D[mt.sum():,3:3+k]=I; D[mt.sum():,-2:]=np.c_[dX,dY]*sc; Yy=np.r_[y[mt],v[mv]]; w=np.r_[wt,wv]
            c,*_=np.linalg.lstsq(D*w[:,None],Yy*w,rcond=None); r=(Yy-D@c)*w
            if mode=='both': L=c[0]+c[1]*(tv[mv]-TM)/1000+c[-2]*Xv+c[-1]*Yv
        return (r,c,(P,e,Tp),k) if full else r
    q0=np.array(q0,float); lo=[q0[0]*.9,0,q0[2]-.6]+([-5] if scale is not None else []); hi=[q0[0]*1.1,emax,q0[2]+.6]+([5] if scale is not None else [])
    if Pfix: lo,hi,z0=lo[1:],hi[1:],q0[1:]
    else: z0=q0
    z0=np.clip(z0,np.array(lo)+1e-6,np.array(hi)-1e-6); xs=[5,.1,.03]+([.3] if scale is not None else []); xs=xs[1:] if Pfix else xs
    s=least_squares(f,z0,bounds=(lo,hi),x_scale=xs,max_nfev=120); r,c,(P,e,Tp),k=f(s.x,True)
    a,b=c[-2],c[-1]; A=np.hypot(a,b); w=np.arctan2(a,b); o=dict(chi2=float(r@r),P=P,e=e,Tp=Tp,w=np.degrees(w),A=A,c=c,r=r,x=s.x)
    if mode!='t': o['K1']=np.hypot(c[(3 if mode=='both' else 0)+1],c[(3 if mode=='both' else 0)+2]); o['Kout']=2*np.pi*C*A/(P*86400*np.sqrt(1-e*e))
    if scale is not None: o['scale']=s.x[3]
    return o
def modes(mode,mt,mv,n=8,**k):
    O=scan(mode,mt,mv); O=O[np.argsort(O[:,0])]; keep=[]
    for o in O:
        if all(abs(np.log(o[1]/q[1]))>.02 for q in keep): keep.append(o)
        if len(keep)>=40: break
    B=[refine(mode,mt,mv,[o[1],o[2],(o[3]-TM)/o[1]],**k) for o in keep]; B.sort(key=lambda b:b['chi2']); U_=[]
    for b in B:
        if all(abs(np.log(b['P']/q['P']))>.01 for q in U_): U_.append(b)
    return U_[:n]
at,av=np.ones(len(t),bool),np.ones(len(tv),bool)
if __name__=='__main__':
    def show(n,B):
        print(n)
        for b in B: print('   P %7.1f  e %.3f  chi2 %7.1f  (+%.1f)  A %5.0f s'%(b['P'],b['e'],b['chi2'],b['chi2']-B[0]['chi2'],b['A'])+('  K1 %.1f Kout %.1f'%(b['K1'],b['Kout']) if 'K1' in b else ''))
    n25=~np.isin(sec,(25,26))
    show('times, all 10 sectors',modes('t',at,av)); show('times without sectors 25 and 26',modes('t',n25,av)); show('times without sector 86',modes('t',sec!=86,av))
    show('velocities alone',modes('v',at,av)); show('both, Gaia sees the pair exactly',modes('both',at,av)); show('both without sectors 25 and 26',modes('both',n25,av))
