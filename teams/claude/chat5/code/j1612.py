# TIC 161287859: one mutual orbit for both clocks and the positions
import sys,itertools,io,contextlib;sys.path.insert(0,'code')
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from p1612 import *
D=np.load('out/d1612.npy');T,d1,e1,d2,e2=D[:6,:5].T
GA=D[6:]
def g_(t,P,e,Tp,w):X,Y=ap.kep(t,P,e,Tp);return np.sin(w)*X+np.cos(w)*Y
def lin(t,y,s,cols):
    W=1/s;A=np.stack(cols,1)*W[:,None];z=np.linalg.lstsq(A,y*W,rcond=None)[0];return (y*W-A@z),z
def tm(q,D2,j1,j2,gaia=True):
    P,e,Tp,w=np.exp(q[0]),q[1],q[2]*np.exp(q[0]),q[3];t1,y1,s1=T,d1,np.hypot(e1,j1)
    if gaia:t1,y1,s1=np.r_[T,GA[:,0]],np.r_[d1,GA[:,1]],np.r_[s1,np.hypot(GA[:,2],j1)]
    g=g_(t1,P,e,Tp,w);r1,z1=lin(t1,y1,s1,[np.ones_like(t1),(t1-2600)/1000,g]);g2=g_(T,P,e,Tp,w);r2,z2=lin(T,D2,np.hypot(e2,j2),[np.ones_like(T),(T-2600)/1000,g2]);return r1,r2,z1,z2
def pos(q,mir=1):
    P,e,Tp,w,i=np.exp(q[0]),q[1],q[2]*np.exp(q[0]),q[3],q[4];X,Y=ap.kep(p.t,P,e,Tp);cw,sw,ci=np.cos(w),np.sin(w),np.cos(i);u=X*cw-Y*sw;v=ci*(X*sw+Y*cw);H=p.pr(np.c_[u*p.c+v*p.s,-v*p.c+u*p.s]);z=np.linalg.lstsq(H,p.y,rcond=None)[0];return (p.y-H@z)[p.keep],z
def fit(D2=d2,use=(1,1,1),j=(40.,60.),gaia=True,starts=None):
    f=lambda q:np.concatenate([x for x,u in zip((*tm(q,D2,*j,gaia)[:2],pos(q)[0]),use) if u]);B=None
    S=starts or [[np.log(P),e,(2370+k*P/6)/P,w,i] for P in(2500,4000,6500) for e in(.1,.4) for k in range(0,6,2) for w in(.8,3.9) for i in(1.0,2.4)]
    for s in S:
        try:r=least_squares(f,s,bounds=([np.log(800),0,-20,-20,0],[np.log(30000),.93,20,20,np.pi]),x_scale=[.05,.05,.03,.2,.1],max_nfev=60)
        except Exception:continue
        if B is None or r.cost<B.cost:B=r
    return B
if __name__=='__main__':
    print('TESS epochs',T.round(),'straight-line leftovers, pair 1:',(lambda r:(r*np.hypot(e1,40)).round())(lin(T,d1,np.hypot(e1,40),[np.ones(6),T/1000])[0]),'pair 2:',(lin(T,d2,np.hypot(e2,60),[np.ones(6),T/1000])[0]*np.hypot(e2,60)).round())
    b=fit();r1,r2,z1,z2=tm(b.x,d2,40,60);rp,zp=pos(b.x);P=np.exp(b.x[0]);J=b.jac;C=np.linalg.pinv(J.T@J);s=np.sqrt(np.diag(C))
    print('all: P %.0f+-%.0f e %.2f+-%.2f Tp %.0f w %.0f+-%.0f i %.0f+-%.0f | chi2 pair1 %.1f (9) pair2 %.1f (6) positions %.0f (115)'%(P,P*s[0],b.x[1],s[1],b.x[2]*P,np.degrees(b.x[3])%360,np.degrees(s[3]),np.degrees(b.x[4]),np.degrees(s[4]),(r1**2).sum(),(r2**2).sum(),(rp**2).sum()),'| delay size pair1 %.0f pair2 %.0f s, ratio %.2f'%(z1[2],z2[2],z2[2]/z1[2]),'size %.2f mas'%np.hypot(*zp))
    pp=fit(use=(0,0,1));print('positions alone %.0f P %.0f e %.2f w %.0f i %.0f'%(2*pp.cost,np.exp(pp.x[0]),pp.x[1],np.degrees(pp.x[3])%360,np.degrees(pp.x[4])))
    # no-wave comparison for the clocks
    print('clocks as straight lines: pair1 %.1f pair2 %.1f'%((lin(np.r_[T,GA[:,0]],np.r_[d1,GA[:,1]],np.hypot(np.r_[e1,GA[:,2]],40),[np.ones(9),np.r_[T,GA[:,0]]/1000])[0]**2).sum(),(lin(T,d2,np.hypot(e2,60),[np.ones(6),T/1000])[0]**2).sum()))
    np.save('out/j1612.npy',b.x)
