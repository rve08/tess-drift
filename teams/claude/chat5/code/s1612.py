import sys;sys.path.insert(0,'code')
from j1612 import *
b0=np.load('out/j1612.npy');rng=np.random.default_rng(2)
W=[b0]+[b0+np.array([dl,de,dp,dw,di]) for dl,de,dp,dw,di in ((.2,.1,-.1,1,-.3),(.3,-.1,.1,-1,-.5),(-.15,.2,0,2,-.2))]
def opp(D2):
    b=fit(D2,starts=W);r1,r2,z1,z2=tm(b.x,D2,40,60);return 2*b.cost,z1[2]*z2[2]<0,z2[2]/z1[2]
c0=opp(d2);print('real: chi2 %.1f opposite %s ratio %.2f'%c0)
z=lin(T,d2,np.hypot(e2,60),[np.ones(6),T/1000])[0]*np.hypot(e2,60);line=d2-z
# a) order of the leftovers of pair 2 swapped (all distinct orders sampled), b) random leftovers of the same size
R=[]
perm=[q for q in itertools.permutations(range(6)) if q!=(0,1,2,3,4,5)];ix=rng.choice(len(perm),200,replace=False)
for k in ix:R.append(opp(line+z[list(perm[k])]))
R=np.array(R,float);print('shuffled: as good and opposite with ratio 1 to 6: %d of 200; median chi2 %.1f'%(((R[:,0]<=c0[0]+1)&(R[:,1]>0)&(-R[:,2]>1)&(-R[:,2]<6)).sum(),np.median(R[:,0])))
np.save('out/s1612.npy',R)
# physics: total mass, parallax and light share, by random draws around the solution
b=fit(starts=W);J=b.jac;C=np.linalg.pinv(J.T@J);O=[];C_=499.0048
B=b.x;ch=np.linalg.cholesky(C+1e-12*np.eye(5));f=lambda q:np.concatenate([*tm(q,d2,40,60)[:2],pos(q)[0]]);x=B.copy();cx=(f(x)**2).sum();N=0
for k in range(14000):
    y=x+.75*ch@rng.normal(size=5)
    if not(np.log(800)<y[0]<np.log(30000) and 0<=y[1]<.93 and 0<y[4]<np.pi):cy=1e9
    else:cy=(f(y)**2).sum()-2*np.log(np.sin(y[4]))
    if np.log(rng.random())<(cx-cy)/2:x,cx=y,cy;N+=1
    if k>2000 and k%8==0:
        r1,r2,z1,z2=tm(x,d2,40,60);P=np.exp(x[0]);rp,zp=pos(x);X,Y=ap.kep(p.t,P,x[1],x[2]*P);cw,sw,ci=np.cos(x[3]),np.sin(x[3]),np.cos(x[4]);u=X*cw-Y*sw;v=ci*(X*sw+Y*cw);M=np.c_[p.base,u*p.c+v*p.s,-v*p.c+u*p.s]*p.W[:,None];q=np.linalg.lstsq(M,p.w*p.W,rcond=None)[0];O.append((P/365.25,x[1],np.degrees(x[4]),z1[2],z2[2],-z2[2]/z1[2],q[2],np.hypot(*zp),np.sin(x[4]),np.degrees(x[3])%360))
O=np.array(O);print('accept %.2f'%(N/14000));np.save('out/mc1612.npy',O)
for k,n in enumerate(('period yr','stretch','tilt','pair1 s','pair2 s','ratio','parallax','light centre mas')):print(n,np.percentile(O[:,k],[2.5,16,50,84,97.5]).round(3))
as_=(abs(O[:,3])+abs(O[:,4]))/C_
for M in(2.5,3,3.5,4):
    a=(M*O[:,0]**2)**(1/3);si=as_/a;print('total mass',M,': tilt from clocks',np.percentile(np.degrees(np.arcsin(np.clip(si,0,1))),[16,50,84]).round(1),'light centre / pair-1 orbit',np.percentile(O[:,7]/(O[:,6]*a/(1+O[:,5])),[16,50,84]).round(2))
