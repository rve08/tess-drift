# V548 Cyg: the size of the orbit in the positions tied to the size in the clocks (through the parallax), so that one set of masses must do everything
import sys,io,contextlib;sys.path.insert(0,'code')
with contextlib.redirect_stdout(io.StringIO()):
    from v548b import *
s0=p0;B4=m.B[:,[0,1,3,4]]
def full(q,split=False):
    lP,e,ph,w,i,rho,a12,a3,plx,O=q;P=np.exp(lP);Tp=ph*P;R=[];si=np.sin(i);X,Y=ap.kep(t,P,e,Tp);g=np.sin(w)*X+np.cos(w)*Y      # z of the third star seen from the pair, in units of the size of the orbit
    for y,s,jj,a in((ye,se,jit[0],-a12*si*499.0048),(yp,sp,jit[1],a3*si*499.0048)):
        W=1/np.hypot(s,jj);B=np.c_[np.ones_like(t),(t-2600)/1000]*W[:,None];yy=(y-SG*a*g)*W;z=np.linalg.lstsq(B,yy,rcond=None)[0];R.append(yy-B@z)
    X,Y=ap.kep(m.t,P,e,Tp);cw,sw,ci=np.cos(w),np.sin(w),np.cos(i);k=a12*plx*(rho/F-1);u=(X*cw-Y*sw)*k;v=ci*(X*sw+Y*cw)*k;N=u*np.cos(O)-v*np.sin(O);E=u*np.sin(O)+v*np.cos(O);y=(m.w-m.pf*plx-E*m.s-N*m.c)*m.W;H=B4*m.W[:,None];z=np.linalg.lstsq(H,y,rcond=None)[0];R.append((y-H@z)[m.k]);return R if split else np.concatenate(R)
best=None
for SG in(1,-1):
    for w0 in(b.x[3],b.x[3]+np.pi):
        for O in np.arange(0,2*np.pi,np.pi/3):
            r=least_squares(full,[b.x[0],b.x[1],b.x[2],w0,b.x[4],b.x[5],s0['a12'],s0['a3'],s0['plx'],O],bounds=([np.log(1500),0,-50,-20,0,0,.2,.2,.5,-20],[np.log(3500),.9,50,20,np.pi,2,9,9,4,20]),x_scale=[.02,.05,.03,.2,.2,.05,.2,.3,.05,.5],max_nfev=80)
            if best is None or r.cost<best[0].cost:best=(r,SG)
r,SG=best;R=full(r.x,True);J=r.jac;C=np.linalg.pinv(J.T@J);rng=np.random.default_rng(5);Q=r.x+rng.multivariate_normal(np.zeros(10),C,2000)
def ph_(q):P=np.exp(q[...,0])/365.25;a=q[...,6]+q[...,7];Mt=a**3/P**2;m3=Mt*q[...,6]/a;return dict(P_yr=P,e=q[...,1],i=np.degrees(q[...,4]),light_share=q[...,5]*q[...,6]/a,third=m3,pair=Mt-m3,total=Mt,mass_share=q[...,6]/a,plx=q[...,8])
print('everything tied: chi2 positions %.0f (free size: 67), eclipses %.1f, pulses %.1f'%tuple((x**2).sum() for x in (R[2],R[0],R[1])))
a,s=ph_(r.x),ph_(Q)
for k in a:print('   %-12s %.3f +- %.3f'%(k,a[k],np.std(s[k])))
