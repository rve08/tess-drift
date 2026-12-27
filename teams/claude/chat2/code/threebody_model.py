# full model: gravity + eclipses of light + velocities + Gaia positions
import numpy as np,ctypes as C,sys,time;sys.path.insert(0,'/home/claude/rv/et')
import tri;tri.L=C.CDLL('/home/claude/rv/tri/nb2.so');L=tri.L;dp=C.POINTER(C.c_double);ip=C.POINTER(C.c_int);P=tri.P
L.setup.argtypes=[dp]+[C.c_double]*4;L.events.argtypes=[C.c_int,ip,ip,dp,dp,dp,dp];L.rvs.argtypes=[C.c_int,dp,C.c_int,dp];L.positions.argtypes=[C.c_int,dp,dp];L.flux.argtypes=[C.c_int,dp,dp,dp]
from tri import setup,rvs,positions,events;import posfit
d=np.load('/home/claude/rv/tri/data.npz');rows,quiet,meta,rv=d['rows'],d['quiet'],d['meta'],d['rv'];sid=rows[:,3].astype(int);kep=rows[:,4]>0
rows=rows.copy();rows[kep,2]=np.maximum(rows[kep,2],8e-4)
V=posfit.load('/home/claude/rv/et/astro/2130107726449834496_EPOCH_ASTROMETRY.csv');pt,psi,pf,pw,pe=np.array([v[:5] for v in V]).T;yr=(pt-1200)/365.25;PB=np.c_[np.sin(psi),np.cos(psi),yr*np.sin(psi),yr*np.cos(psi)];AU=215.032
def flux(t,q):t=np.ascontiguousarray(t,float);q=np.array(q,float);o=np.zeros(len(t));L.flux(len(t),P(t),P(q),P(o));return o
# p: 14 gravity, RA RB RC lB lC dT(extra light TESS) dK(extra light Kepler) uA gam theta fCg(light of C for Gaia)
N='mA mB mC P1 Tc1 h1 k1 i1 P2 Tc2 h2 k2 i2 dOm RA RB RC lB lC dT dK uA gam theta fCg'.split()
def lq(p,dil):lA=1-p[17]-p[18];s=1-dil;return [p[14],p[15],p[16],lA*s,p[17]*s,p[18]*s,p[21],.2,.45,.15]
# segment bookkeeping for the free straight baselines
segs=[np.where(sid==k)[0] for k in range(sid.max()+1)]
kt=[1685.72-11.00477*n for n in range(200,330)];KW=[(-1814.5,-1724.8),(-1431.6,-1364.7),(-1165.8,-985.),(-793.5,-609.)];kt=[t for t in kt if any(a<t<b for a,b in KW)]
def res(p,full=False,S=1.,parts=False,sets='lkvpq'):
    setup(p[:14],h=.4);f=np.where(kep,0,0.)
    f=flux(rows[:,0],lq(p,p[19]));fk=flux(rows[kep,0],lq(p,p[20]));f[kep]=fk
    r1=np.zeros(len(rows));w=1/rows[:,2]
    for ix in segs:
        x=rows[ix,0]-rows[ix,0].mean();X=np.c_[f[ix],f[ix]*x]*w[ix,None];y=rows[ix,1]*w[ix];q=np.linalg.lstsq(X,y,rcond=None)[0];r1[ix]=y-X@q
    r2=(p[22]+rvs(rv[:,0])-rv[:,1])/np.hypot(rv[:,2],.5)
    ok=events([0]*len(kt),[1]*len(kt),kt,[3]*len(kt),[1]*len(kt));r3=np.maximum(p[14]+p[15]+.02-ok[:,1],0)/.01
    x=positions(pt);lB=p[17]*(1-p[24]);c=((1-lB-p[24])*x[:,0:2]+lB*x[:,3:5]+p[24]*x[:,6:8])/AU;ct,st=np.cos(p[23]),np.sin(p[23]);ea=(ct*c[:,0]-st*c[:,1])*MIR;no=st*c[:,0]+ct*c[:,1]
    X=np.c_[PB,pf+ea*np.sin(psi)+no*np.cos(psi)];q=np.linalg.lstsq(X[PK],pw[PK],rcond=None)[0];r4=(pw-X@q)[PK]/.13
    qk=quiet[quiet[:,0]<0];qf=flux(quiet[:,0],lq(p,p[19]));m=qf<.9995;r5=((1-qf)/.004)[m];r5=np.array([np.sqrt((r5**2).sum())])
    pr=np.array([(p[21]-.3)/.1,(p[24]-p[18])/.02,p[19]/.1])
    if full: return dict(f=f,lc=r1,rv=r2,kep=r3,pos=r4,quiet=r5,plx=q[4],x=x)
    r=np.concatenate([r1/S,r2,r3,r4,r5,pr]);return np.nan_to_num(r,nan=1e3,posinf=1e3,neginf=-1e3)
MIR=1.;PK=np.ones(len(pt),bool)
sc=np.array([.3,.2,.2,1e-3,5e-3,.01,.01,.01,1,2,.03,.03,.005,.05,.1,.05,.1,.01,.01,.05,.05,.1,.3,.1,.02])
lb=np.array([.5,.2,.2,10.99,2797.0,-.4,-.4,1.35,560,2400,-.9,-.9,1.4,-3.2,.8,.3,.3,0,0,-.3,-.3,0,-35,-10,0]);ub=np.array([4,3,3,11.02,2797.6,.4,.4,1.79,605,3100,.9,.9,1.74,3.2,5,2.5,2.5,.4,.4,.7,.7,.9,-15,10,.4])
