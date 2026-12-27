"""Flat three-star model for a tight system: single eclipse times (TESS) + speed of the pair's centre (Gaia)."""
import sys,ctypes,numpy as np,pandas as pd
W='/home/claude/tess-drift/bulk/'; sys.path.insert(0,W)
from scipy.optimize import least_squares
L=ctypes.CDLL(W+'tb/tb.so'); dp=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS'); ip=ctypes.POINTER(ctypes.c_int)
L.run.argtypes=[dp,dp,ctypes.c_double,ctypes.c_double,ctypes.c_double,dp,ctypes.c_int,dp,dp,ctypes.c_int,dp,ip]; L.run.restype=ctypes.c_int
GM=2.959122082855911e-4; AUD=149597870.7/86400.; BT=2455197.5-2457000.
def kepE(M,e):
    E=M+e*np.sin(M)
    for _ in range(50): E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def rel(P,mt,h,k,Tc,t0,inc=np.pi/2,node=0.):
    """relative vector of a body that is farthest (angle 90 deg) at Tc; returns x,y,z and speeds at t0"""
    e=np.hypot(h,k); w=np.arctan2(k,h); a=(GM*mt*(P/2/np.pi)**2)**(1/3); f=np.pi/2-w; E=2*np.arctan2(np.sqrt(1-e)*np.sin(f/2),np.sqrt(1+e)*np.cos(f/2)); M=E-e*np.sin(E)+2*np.pi*(t0-Tc)/P; E=kepE(M%(2*np.pi),e); n=2*np.pi/P; r=1-e*np.cos(E); X=a*(np.cos(E)-e); Y=a*np.sqrt(1-e*e)*np.sin(E); Vx=-a*n*np.sin(E)/r; Vy=a*n*np.sqrt(1-e*e)*np.cos(E)/r; c,s=np.cos(w),np.sin(w)
    u,v=X*c-Y*s,X*s+Y*c; du,dv=Vx*c-Vy*s,Vx*s+Vy*c                       # u along the node line, v towards 'farthest'
    P3=lambda u,v:np.array([u*np.cos(node)-v*np.cos(inc)*np.sin(node),u*np.sin(node)+v*np.cos(inc)*np.cos(node),v*np.sin(inc)]); return P3(u,v),P3(du,dv)
def state(p,t0):
    m1,m2,m3,P1,T1,h1,k1,P2,T2,h2,k2=p[:11]; i2,O2=(p[11],p[12]) if len(p)>11 else (np.pi/2,0.); mb=m1+m2; Mt=mb+m3; r,v=rel(P1,mb,h1,k1,T1,t0); R,V=rel(P2,Mt,h2,k2,T2,t0,i2,O2)
    b,vb=R*m3/Mt,V*m3/Mt; c,vc=-R*mb/Mt,-V*mb/Mt; return np.array([m1,m2,m3]),np.concatenate([b+r*m2/mb,b-r*m1/mb,c,vb+v*m2/mb,vb-v*m1/mb,vc])
def run(p,t0,lo,hi,trv=np.zeros(0),steps=50):
    m,xv=state(p,t0); h=p[3]/steps; E=[]; Tt=[]; g=np.zeros(len(trv)); 
    for t1,s in ((hi,1),(lo,-1)):
        ecl=np.zeros(6*4000); ter=np.zeros(400); nt=ctypes.c_int(0); k=np.flatnonzero((trv>=t0) if s>0 else (trv<t0)); k=k[np.argsort(s*trv[k])]; tr=np.ascontiguousarray(trv[k]); o=np.zeros(len(k)); n=L.run(m,np.ascontiguousarray(xv),t0,t1,s*h,ecl,4000,tr,o,len(k),ter,ctypes.byref(nt)); E.append(ecl[:6*n].reshape(-1,6)); Tt.append(ter[:2*nt.value].reshape(-1,2)); g[k]=o*AUD
    E=np.vstack(E); T=np.vstack(Tt); return E[np.argsort(E[:,0])],T[np.argsort(T[:,0])],g
def singles(tic,row,width=.36,ref=None,p2=.5):
    """single eclipse times against a template from the star itself"""
    import quadcheck,etv
    z=quadcheck.get(tic,60); tt,f,s=etv.prep(z); f0=row.frequency; R=[]
    X=(tt-BT-row.reference_time)*f0-row.derived_primary_ecl_phase; P=1/f0
    for kind,p0 in ((0,0.),(1,p2)):
        E=np.round(X-p0).astype(int); xx=(X-p0-E)*P; sel=np.abs(xx)<width; tm=np.linspace(-width,width,61)[:-1]+width/60; sh={}
        for it in range(4):
            y=xx.copy()
            for q,d in sh.items(): y[E==q]-=d
            sl=np.abs(y)<width; tm,tp=etv.binmed(y[sl],f[sl],-width,width,72); g=np.isfinite(tp); tp=np.interp(tm,tm[g],tp[g]); base=np.percentile(tp,90); out=[]
            for q in np.unique(E[sel]):
                m=sel&(E==q); x=xx[m]
                if m.sum()<8 or (np.abs(x-sh.get(q,0))<.12).sum()<4 or (x<sh.get(q,0)-.1).sum()<2 or (x>sh.get(q,0)+.1).sum()<2: continue
                G=np.linspace(-.05,.05,101)+sh.get(q,0); C=[]
                for d in G:
                    A=np.stack([np.ones(m.sum()),x,np.interp(x-d,tm,tp)-base]); cf,*_=np.linalg.lstsq(A.T,f[m],rcond=None); C.append(np.sum((f[m]-cf@A)**2))
                j=int(np.argmin(C))
                if j in (0,100): continue
                pf=np.polyfit(G[j-1:j+2]-G[j],C[j-1:j+2],2); d=G[j]-pf[1]/(2*pf[0]); sh[q]=d; out.append((kind,q,BT+row.reference_time+(q+p0+row.derived_primary_ecl_phase)*P+d,np.sqrt(C[j]/max(m.sum()-4,1)/pf[0]),d*86400,np.median(s[m])))
        R+=out
    return np.array(R)
