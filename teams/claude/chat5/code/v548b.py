# V548 Cyg: direction of the slide, period check, one fit to positions and both clocks, masses
import sys;sys.path.insert(0,'code')
from v548 import *
d=np.load('out/v548_fit.npz');V,F,keep,fl,qB=d['V'],d['F'],d['keep'],float(d['fl']),d['qB'];m=M(V,F,fl,keep);P,e,Tp,rho=np.exp(qB[0]),qB[1],qB[2]*np.exp(qB[0]),qB[3]
# 3. measured slide against the predicted one, and against the same turned by 90 degrees
r,z=m.slide(qB);X,Y=ap.kep(m.t,P,e,Tp);N=X*z[0]+Y*z[2];E=X*z[1]+Y*z[3]     # north, east of the unit vector field
k1=rho*(1/F-1);H=np.c_[m.H4(P,e,Tp),(N*m.c+E*m.s)*k1,(-E*m.c+N*m.s)*k1];Hp=m.pr(H);q,*_=np.linalg.lstsq(Hp,m.y,rcond=None);C=np.linalg.inv(Hp.T@Hp);print('3. slide along the predicted line %.3f +- %.3f of the predicted size, sideways %.3f +- %.3f: angle %.1f deg'%(q[4],C[4,4]**.5,q[5],C[5,5]**.5,np.degrees(np.arctan2(q[5],q[4]))))
low=F<.9;b=np.unique(np.round(m.t[low]));print('   visits in eclipse',low.sum(),'on dates',b.astype(int))
# leave out the deepest visits one by one
for j in np.where(F<.75)[0]:
    kk=keep.copy();kk[j]=False;mm=M(V,F,fl,kk);x=least_squares(lambda q:mm.slide(q)[0],qB,bounds=([np.log(1200),0,-50,-3],[np.log(4000),.9,50,3]),x_scale=[.03,.1,.05,.1]);print('   without the visit at %.0f (F %.2f): rho %.3f chi2 %.0f'%(V[j,0],F[j],x.x[3],2*x.cost),end=';')
print()
c,x=m.best('slide',5.52*365.25,True);print('5. period fixed to 5.52 years: chi2 %.1f (free %.1f) e %.2f rho %.3f'%(c,(r**2).sum(),x[1],x[3]))
for p in(1700,1850,2000,2100,2200,2350,2600):print('   P %d: %.0f'%(p,m.best('slide',p,True)[0]),end='')
print()
# both clocks and the positions with one orbit
K=json.load(open('/mnt/user-data/uploads/tess-drift/teams/claude/chat2/data/v548cyg_clocks.json'));t,ye,se,yp,sp=(np.array(K[k]) for k in('mid_time_btjd','eclipse_delay_s','eclipse_err_s','pulse_delay_s','pulse_err_s'))
def joint(q,j=(0,0),full=False):
    P,e,Tp,w,i,rho=np.exp(q[0]),q[1],q[2]*np.exp(q[0]),q[3],q[4],q[5];X,Y=ap.kep(t,P,e,Tp);g=np.sin(w)*X+np.cos(w)*Y;R=[];A=[]
    for y,s,jj in((ye,se,j[0]),(yp,sp,j[1])):
        W=1/np.hypot(s,jj);B=np.c_[np.ones_like(t),(t-2600)/1000,g]*W[:,None];z=np.linalg.lstsq(B,y*W,rcond=None)[0];R.append(y*W-B@z);A.append(z[2])
    X,Y=ap.kep(m.t,P,e,Tp);cw,sw,ci=np.cos(w),np.sin(w),np.cos(i);u=(X*cw-Y*sw)*(rho/F-1);v=ci*(X*sw+Y*cw)*(rho/F-1);H=m.pr(np.c_[u*m.c+v*m.s,-v*m.c+u*m.s]);z=np.linalg.lstsq(H,m.y,rcond=None)[0];R.append(m.y-H@z);return (R,A,z) if full else np.concatenate(R)
a,i,w,O=ap.TI(z);jit=[0,0]
for _ in range(5):
    b=min((least_squares(lambda q:joint(q,jit),[qB[0],qB[1],qB[2],w0,i0,rho],bounds=([np.log(1500),0,-50,-10,0,0],[np.log(3500),.9,50,10,np.pi,2]),x_scale=[.02,.05,.03,.2,.2,.05],max_nfev=80) for w0 in(np.radians(w),np.radians(w)+np.pi) for i0 in(np.radians(i),np.pi-np.radians(i))),key=lambda r:r.cost);R,A,zz=joint(b.x,jit,True)
    for n in(0,1):
        c=(R[n]**2).sum()/(len(t)-4.5);s=(se,sp)[n];jit[n]=np.sqrt(max(0,(jit[n]**2+np.median(s)**2)*max(c,.01)-np.median(s)**2)) if c>1 or jit[n]>0 else 0
J=b.jac;C=np.linalg.pinv(J.T@J);rng=np.random.default_rng(2)
def phys(q):
    R,A,zz=joint(q,jit,True);P=np.exp(q[0]);si=np.sin(q[4]);a12,a3=abs(A[0])/499.0048/si,abs(A[1])/499.0048/si;Mt=(a12+a3)**3/(P/365.25)**2;m3=Mt*a12/(a12+a3);u=m.w;X,Y=ap.kep(m.t,P,q[1],q[2]*P);cw,sw,ci=np.cos(q[3]),np.sin(q[3]),np.cos(q[4]);uu=(X*cw-Y*sw)*(q[5]/F-1);v=ci*(X*sw+Y*cw)*(q[5]/F-1);G=np.c_[m.B,uu*m.c+v*m.s,-v*m.c+uu*m.s]*m.W[:,None];l=np.linalg.lstsq(G,m.w*m.W,rcond=None)[0];mm=a12/(a12+a3);return dict(P_yr=P/365.25,e=q[1],w=np.degrees(q[3])%360,i=np.degrees(q[4]),rho=q[5],a12=a12,a3=a3,m3_share=mm,light_share=q[5]*mm,total=Mt,m3=m3,pair=Mt-m3,plx=l[2],size_check=np.hypot(l[5],l[6])/l[2]/(a12))
p0=phys(b.x);D=[phys(b.x+np.linalg.cholesky(C+1e-16*np.eye(6))@rng.normal(size=6)) for _ in range(400)]
print('one orbit for positions and both clocks: chi2 positions %.0f, eclipses %.1f, pulses %.1f; extra clock scatter %.0f and %.0f s; sign of the clocks %s'%((R[2]**2).sum(),(R[0]**2).sum(),(R[1]**2).sum(),*jit,'opposite' if A[0]*A[1]<0 else 'same'))
for k in p0:print('   %-12s %.3f +- %.3f'%(k,p0[k],np.std([x[k] for x in D])))
