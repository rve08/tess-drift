# step 5 and 6: one orbit for my eclipse delays, my pulse delays and Gaia's positions; clocks alone; positions alone; random draws
import sys,pickle,io,contextlib;sys.path.insert(0,'code')
import numpy as np,ap,slide
from scipy.optimize import least_squares
from slide import M
C_=499.0048;TIC=sys.argv[1];SID={'255921197':'2274766275128228352','202490797':'1616781928241415936'}[TIC]
slide.S_,slide.TIC=SID,TIC;V=slide.load();ph=V[:,9];med=np.nanmedian(np.sort(ph)[np.isfinite(ph).sum()//3:]);F=np.where(np.isfinite(ph),ph/med,1.);D=np.load(f'out/sc6_{TIC}.npz');t,ye,yp=D['T'],D['e'],D['d'];se=np.hypot(D['ee']*1.4,8);sp=np.hypot(D['er'],8)
RP=(900,1200) if TIC[0]=='2' and TIC[1]=='5' else (2000,6000)
def clk(P,e,Tp,w,i,a12,a3,split=False):
    X,Y=ap.kep(t,P,e,Tp);g=(np.sin(w)*X+np.cos(w)*Y)*np.sin(i);R=[];Z=[]      # line-of-sight place of the third star seen from the pair, in units of the whole orbit; positive = farther away
    for y,s,a in((ye,se,-a12),(yp,sp,a3)):
        W=1/s;B=np.c_[np.ones_like(t),(t-2600)/1000]*W[:,None];yy=(y-a*g*C_)*W;z=np.linalg.lstsq(B,yy,rcond=None)[0];R.append(yy-B@z)
    return R
def clocks():
    b=[]
    f=lambda q:np.concatenate(clk(np.exp(q[0]),q[1],q[2]*np.exp(q[0]),q[3],np.pi/2,q[4],q[5]))
    for P in np.geomspace(RP[0],RP[1]*(2 if TIC[1]=='0' else 1),5):
        for e in(.2,.6):
            for p0 in np.arange(0,1,.25):
                for w in(0,1.5,3.1,4.6):
                    r=least_squares(f,[np.log(P),e,p0+2600//P,w,1.5,2.],bounds=([np.log(RP[0]*.7),0,-50,-20,.05,.05],[np.log(RP[1]*4),.95,50,20,20,20]),x_scale=[.05,.1,.05,.3,.3,.3],max_nfev=40);b.append((2*r.cost,r.x))
    b.sort(key=lambda x:x[0]);return b
fl=.03;keep=np.ones(len(V),bool)
for it in range(10):
    m=M(V,F,fl,keep);cA,qA=m.best('plain',1040.) if TIC[1]=='5' else min((m.best('plain',P) for P in(2400.,3000.,3600.)),key=lambda x:x[0]);r=m.plain(qA)[0];n=keep&(abs(r)<5);dof=keep.sum()-12
    if (n==keep).all() and abs(cA/dof-1)<.03:break
    keep=n;fl=max(fl*np.sqrt(max(cA/dof,.05)),1e-3)
print(TIC,'positions alone: noise %.3f mas, %d of %d visits, straight line %.0f, orbit %.0f: P %.0f d e %.2f'%(fl,keep.sum(),len(V),m.line,cA,np.exp(qA[0]),qA[1]))
for P in ((1000,1020,1040,1060,1080) if TIC[1]=='5' else (2000,2400,2700,2900,3000,3100,3300,3600,4200)):print('   P fixed %d: %.0f'%(P,m.best('plain',float(P),True)[0]),end='')
print()
K=clocks();fac=np.sqrt(K[0][0]/(2*len(t)-10));se*=fac;sp*=fac;print('clock errors scaled by %.2f'%fac);K=clocks();print('clocks alone: misfit %.1f (%d points): P %.0f e %.2f w %.0f sizes %.2f %.2f AU'%(K[0][0],2*len(t),np.exp(K[0][1][0]),K[0][1][1],np.degrees(K[0][1][3])%360,K[0][1][4],K[0][1][5]))
def cfix(P):
    f=lambda q:np.concatenate(clk(P,q[0],q[1]*P,q[2],np.pi/2,q[3],q[4]));return min(2*least_squares(f,[e,p0+2600//P,w,1.5,2.],bounds=([0,-50,-20,.05,.05],[.95,50,20,20,20]),x_scale=[.1,.05,.3,.3,.3],max_nfev=40).cost for e in(.2,.6) for p0 in np.arange(0,1,.25) for w in(0,1.5,3.1,4.6))
for P in ((1020,1030,1040,1050,1060) if TIC[1]=='5' else (2000,2400,2700,3000,3300,3700,4500,6000)):print('   P fixed %d: %.1f'%(P,cfix(P)),end='')
print()
B4=m.B[:,[0,1,3,4]];r3='rho'
def full(q,split=False):
    lP,e,ph0,w,i,rho,a12,a3,plx,O=q;P=np.exp(lP);Tp=ph0*P;R=clk(P,e,Tp,w,i,a12,a3);X,Y=ap.kep(m.t,P,e,Tp);cw,sw,ci=np.cos(w),np.sin(w),np.cos(i);k=a12*plx*(rho/F-1);u=(X*cw-Y*sw)*k;v=ci*(X*sw+Y*cw)*k;N=u*np.cos(O)-v*np.sin(O);E=u*np.sin(O)+v*np.cos(O);y=(m.w-m.pf*plx-E*m.s-N*m.c)*m.W;H=B4*m.W[:,None];z=np.linalg.lstsq(H,y,rcond=None)[0];R.append((y-H@z)[m.k]);return R if split else np.concatenate(R)
b=K[0][1];S=[]
for w0 in(0,np.pi):
    for O in np.arange(0,2*np.pi,np.pi/3):
        for i0 in(1.2,1.9):
            for rh in(.6,1.4):
                for P0 in((1044.,) if TIC[1]=='5' else (2800.,3100.)):
                    for (x1,x2,x3) in([(b[1],b[2]*np.exp(b[0])/P0,b[3]+w0)]+([] if TIC[1]=='5' else [(.6,2600//P0+z,ww+w0) for z in(0,.33,.66) for ww in(.7,2.)])):
                        q0=[np.log(P0),min(x1,.85),x2,x3,i0,rh,b[4] if TIC[1]=='5' else 2.8,b[5] if TIC[1]=='5' else 3.2,3.34 if TIC[1]=='5' else 4.2,O]
                        try:r=least_squares(full,q0,bounds=([np.log(RP[0]*.8),0,-50,-20,0,0,.05,.05,.5,-20],[np.log(RP[1]),.95,50,20,np.pi,2.64,20,20,9,20]),x_scale=[.02,.05,.03,.2,.2,.05,.2,.3,.05,.5],max_nfev=60)
                        except Exception:continue
                        S.append((2*r.cost,r))
S.sort(key=lambda x:x[0]);phys=lambda q:(lambda P,a,Mt:dict(P_yr=P,e=q[...,1],w=np.degrees(q[...,3])%360,i=np.degrees(q[...,4]),third_light=q[...,5]*q[...,6]/a,third=Mt*q[...,6]/a,pair=Mt*q[...,7]/a,ratio=q[...,7]/q[...,6],plx=q[...,8]))(np.exp(q[...,0])/365.25,q[...,6]+q[...,7],(q[...,6]+q[...,7])**3/(np.exp(q[...,0])/365.25)**2)
seen=[]
for c,r in S:
    a=phys(r.x);key=(round(a['third_light'],1),int(np.cos(np.radians(a['i']))>0),round(a['P_yr'],1))
    if key in seen or c>S[0][0]+40:continue
    seen.append(key);R=full(r.x,True);print('joint %.1f (eclipses %.1f, pulses %.1f, positions %.1f):'%(c,*[(x**2).sum() for x in R]),' '.join(f'{k} {v:.3f}' for k,v in a.items()),flush=True)
    if len(seen)>5:break
r=S[0][1];rng=np.random.default_rng(5);J=r.jac;C=np.linalg.pinv(J.T@J);ch=np.linalg.cholesky(C+1e-14*np.eye(10));lo=np.array([0,0,-50,-20,0,0,.05,.05,.5,-20]);hi=np.array([12,.95,50,20,np.pi,2.64,60,60,9,20]);x=r.x.copy();cx=2*r.cost;Q=[];n=0
for k in range(40000):
    y=x+.55*ch@rng.normal(size=10)
    if (y<lo).any() or (y>hi).any():continue
    cy=(full(y)**2).sum()
    if np.log(rng.random())<(cx-cy)/2:x,cx=y,cy;n+=1
    if k>4000 and k%10==0:Q.append(x)
Q=np.array(Q);print('accept %.2f'%(n/40000));
for k,v in phys(Q).items():print('   %-12s %.3f  68%% %.3f-%.3f  95%% %.3f-%.3f'%(k,*np.percentile(v,[50,16,84,2.5,97.5])))
np.savez(f'out/sc7_{TIC}.npz',Q=Q,best=r.x)
