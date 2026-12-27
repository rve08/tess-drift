# TIC 161287859: delays of both rhythms in every TESS data set and in Gaia's brightness points (per 1.4 years)
import sys,glob;sys.path.insert(0,'code')
import numpy as np
from scipy.optimize import least_squares
from k177 import trend,blocks
from gfold import rd
P1,P2=.5662256,.2695186;T0=2600.;N1,N2=14,6
def H(t,P,n,d=0.):x=2*np.pi*((t-T0)-d/86400)/P;return np.stack([g(k*x) for k in range(1,n+1) for g in(np.cos,np.sin)],1)
S=[]
for f in sorted(glob.glob('lc4/161287859_*.npz'),key=lambda x:int(x.split('_')[-1][:-4])):
    d=np.load(f);S.append(('120s-%d'%d['meta'][0],d['t'],d['f'].astype(float)))
d=np.load('ffi/161287859_spoc_14.npz');S.append(('ffi-14',d['t'],d['f']))
def clean(t,y):
    y=y/np.median(y);k=np.zeros(len(t),bool);e=np.r_[0,np.flatnonzero(np.diff(t)>.4)+1,len(t)];n=60
    for a,b in zip(e[:-1],e[1:]):
        if b-a>400 or (len(t)<4000 and b-a>150):k[a:b]=1
    return t[k],y[k]
def tr(t,deg=4):
    C=[];e=np.r_[0,np.flatnonzero(np.diff(t)>.4)+1,len(t)]
    for a,b in zip(e[:-1],e[1:]):
        for k in range(deg+1):z=np.zeros(len(t));z[a:b]=np.linspace(-1,1,b-a)**k;C.append(z)
    return np.array(C).T
D=[(n,*clean(t,y)) for n,t,y in S]
def expo(n):return 1800/86400 if n=='ffi-14' else 120/86400
def smear(n,P,N):e=expo(n);k=np.arange(1,N+1);v=np.sinc(k*e/P);return np.repeat(v,2)
# common shapes, delays per set; then errors from halves of each set
a1=a2=None;dl={n:[0.,0.] for n,_,_ in D};amp={n:[1.,1.] for n,_,_ in D}
for it in range(12):
    A=[];B=[]
    for n,t,y in D:
        m=tr(t);X=np.c_[H(t,P1,N1,dl[n][0])*smear(n,P1,N1)*amp[n][0],H(t,P2,N2,dl[n][1])*smear(n,P2,N2)*amp[n][1]];Q=np.linalg.qr(m)[0];X=X-Q@(Q.T@X);z=y-Q@(Q.T@y);w=1/np.std(z)*1.;st=max(1,len(t)//3000);A.append(X[::st]);B.append(z[::st])
    q=np.linalg.lstsq(np.concatenate(A),np.concatenate(B),rcond=None)[0];a1,a2=q[:2*N1],q[2*N1:]
    for n,t,y in D:
        m=tr(t);s1=lambda d:H(t,P1,N1,d)*smear(n,P1,N1)@a1;s2=lambda d:H(t,P2,N2,d)*smear(n,P2,N2)@a2;d1,d2=dl[n];h=5.;X=np.c_[s1(d1),(s1(d1+h)-s1(d1-h))/2/h,s2(d2),(s2(d2+h)-s2(d2-h))/2/h,m];c,*_=np.linalg.lstsq(X,y,rcond=None);dl[n]=[d1+c[1]/c[0],d2+c[3]/c[2]];amp[n]=[c[0],c[2]]
def err(n,t,y):
    # scatter of the delays between eight pieces of the sector
    R=[]
    for ix in np.array_split(np.arange(len(t)),8):
        tt,yy=t[ix],y[ix];m=tr(tt);X=[];d1,d2=dl[n];h=5.;s1=lambda d:H(tt,P1,N1,d)*smear(n,P1,N1)@a1;s2=lambda d:H(tt,P2,N2,d)*smear(n,P2,N2)@a2;X=np.c_[s1(d1),(s1(d1+h)-s1(d1-h))/2/h,s2(d2),(s2(d2+h)-s2(d2-h))/2/h,m];c,*_=np.linalg.lstsq(X,yy,rcond=None);R.append((c[1]/c[0],c[3]/c[2]))
    R=np.array(R);return R.std(0,ddof=1)/np.sqrt(8)
out=[]
for n,t,y in D:
    e=err(n,t,y);out.append((t.mean(),dl[n][0],max(e[0],2),dl[n][1],max(e[1],4),amp[n][0],amp[n][1]));print(n,'%.0f'%t.mean(),'pair1 %.1f +- %.1f  pair2 %.1f +- %.1f  sizes %.3f %.3f'%tuple(out[-1][1:]))
g=rd('161287859x');t,f,e=g.T;y=f/np.median(f);print('Gaia',len(t),t.min(),t.max(),'err',np.median(e/f))
ed=np.quantile(t,[0,1/3,2/3,1]);
def gres(q):
    r=[];A=[]
    for j in range(3):
        k=(t>=ed[j])&(t<=ed[j+1] if j==2 else t<ed[j+1]);r.append(y[k]-q[6]-q[7]*(H(t[k],P1,N1,q[2*j])@a1)-q[8]*(H(t[k],P2,N2,q[2*j+1])@a2))
    return np.concatenate(r)
best=None
for s1 in range(-3000,3001,600):
    for s2 in range(-6000,6001,1500):
        try:b=least_squares(gres,[s1,s2]*3+[1,1,1],loss='soft_l1',f_scale=.01,x_scale=[50,200]*3+[.01,.05,.3],max_nfev=40)
        except Exception:continue
        if best is None or b.cost<best.cost:best=b
b=best;C=np.linalg.inv(b.jac.T@b.jac)*2*b.cost/(len(t)-9);sd=np.sqrt(np.diag(C));print('Gaia rms %.4f sizes %.3f %.3f+-%.3f'%(np.std(gres(b.x)),b.x[7],b.x[8],sd[8]))
for j in range(3):
    k=(t>=ed[j])&(t<=ed[j+1]);out.append((t[k].mean(),b.x[2*j],sd[2*j],b.x[2*j+1],sd[2*j+1],b.x[7],b.x[8]));print('Gaia %.0f pair1 %.0f +- %.0f pair2 %.0f +- %.0f'%tuple(out[-1][:5]))
np.save('out/d1612.npy',np.array(out))
