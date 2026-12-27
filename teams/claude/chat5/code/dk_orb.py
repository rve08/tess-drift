
# orbit of the visible star: Gaia DR4 positions per visit + time of the fade (+ Gaia speeds for star A)
import numpy as np,pandas as pd,sys
sys.path.insert(0,'/root/work/code')
import ap
AU=1.495978707e8
def ens(lp,x0,n,burn,seed=0,scale=1e-3):
    """affine-invariant sampler (Goodman & Weare); lp takes one vector"""
    r=np.random.default_rng(seed);x=np.array(x0,float);m,k=x.shape;l=np.array([lp(q) for q in x]);out=[];L=[]
    for it in range(n):
        for h in(0,1):
            I=np.arange(h,m,2);J=np.arange(1-h,m,2);z=(1+r.random(len(I)))**2/2;j=r.choice(J,len(I));y=x[j]+z[:,None]*(x[I]-x[j]);ly=np.array([lp(q) for q in y])
            a=np.log(r.random(len(I)))<(k-1)*np.log(z)+ly-l[I];x[I[a]]=y[a];l[I[a]]=ly[a]
        if it>=burn:out.append(x.copy());L.append(l.copy())
    return np.concatenate(out),np.concatenate(L)
def nu2M(nu,e):
    E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2));return E-e*np.sin(E)
def Tperi(Tc,P,e,w):      # Tc: visible star farthest away (companion in front): w+nu=90 deg
    return Tc-P*nu2M(np.pi/2-w,e)/(2*np.pi)
class Orb:
    def __init__(s,sid,P,Tc,sTc,plx,rv=None,floor=0.):
        s.p=ap.Pos(ap.load(sid),floor=floor);s.P=P;s.Tc=Tc;s.sTc=sTc;s.plx=plx;s.rv=rv
    def lp(s,q,full=False):
        h,k,ci,Tc=q[:4];e=h*h+k*k
        if e>.9 or abs(ci)>.5:return -np.inf
        w=np.arctan2(k,h);Tp=Tperi(Tc,s.P,e,w);c,a,O=s.p.tied(s.P,e,Tp,w,np.arccos(ci));L=-.5*c[0]
        if s.sTc:L-=.5*((Tc-s.Tc)/s.sTc)**2
        if s.rv is not None:
            t,v,ev=s.rv;K=2*np.pi*a[0]/s.plx*AU/(s.P*86400)*np.sqrt(1-ci*ci)/np.sqrt(1-e*e);X,Y=ap.kep(t,s.P,e,Tp);r=np.hypot(X,Y);u=K*((X*np.cos(w)-Y*np.sin(w))/r+e*np.cos(w));W=1/(ev**2+q[4]**2) if len(q)>4 else 1/ev**2
            g=((v-u)*W).sum()/W.sum();L+=-.5*(((v-u-g)**2)*W).sum()+.5*np.log(W).sum()
            if len(q)>4 and not 0<=q[4]<60:return -np.inf
        return (L,a[0],O[0],c[0]) if full else L
