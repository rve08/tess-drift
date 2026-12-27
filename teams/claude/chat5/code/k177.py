# Kill attempt on the second pair in TIC 177118376. Rule: RULE_kill_177118376.md
import sys;sys.path.insert(0,'code')
import numpy as np,glob
from numpy.linalg import lstsq
P1,P2=.4112924,.645552
def load(kind='pdc'):
    R=[]
    for f in sorted(glob.glob('lc4/177118376_*.npz'),key=lambda x:int(x.split('_')[-1][:-4])):
        d=np.load(f);t=d['t'];y=(d['f'] if kind=='pdc' else d['sap']).astype(float);g=np.isfinite(y)&np.isfinite(t);t,y=t[g],y[g];s=int(d['meta'][0]);cr=float(d['meta'][3])
        # half-day running median takes out slow trends; 0.41 and 0.65 d signals survive because it is applied to the leftovers of a first harmonic fit
        R.append((s,t,y/np.median(y),cr))
    return R
def H(t,P,n,T0=0.):x=2*np.pi*(t-T0)/P;return np.stack([g(k*x) for k in range(1,n+1) for g in(np.cos,np.sin)],1)
def blocks(t):  # orbits of the satellite: trends are fitted per piece
    e=np.r_[0,np.flatnonzero(np.diff(t)>.4)+1,len(t)];return [(a,b) for a,b in zip(e[:-1],e[1:]) if b-a>400]
def trend(t,deg=4):
    C=[]
    for a,b in blocks(t):
        x=np.zeros(len(t));x[a:b]=1;z=np.zeros(len(t));z[a:b]=np.linspace(-1,1,b-a)
        for k in range(deg+1):C.append(x*z**k)
    return np.array(C).T
def fit(t,y,P1_,P2_,n1=10,n2=6,deg=4):
    keep=np.zeros(len(t),bool)
    for a,b in blocks(t):keep[a:b]=1
    t,y=t[keep],y[keep];A=np.c_[trend(t,deg),H(t,P1_,n1,2600),H(t,P2_,n2,2600)];k=np.ones(len(t),bool)
    for _ in range(4):
        q=lstsq(A[k],y[k],rcond=None)[0];r=y-A@q;s=1.4826*np.median(abs(r[k]-np.median(r[k])));n=abs(r)<4*s
        if (n==k).all():break
        k=n
    m=trend(t,deg).shape[1];C=np.linalg.inv(A[k].T@A[k])*s*s;return q,m,t,y,A,r,k,s,C
if __name__=='__main__':
    for kind in('pdc','sap'):
        R=load(kind);print(kind,len(R),'sectors');out=[]
        for s,t,y,cr in R:
            q,m,tt,yy,A,r,k,sg,C=fit(t,y,P1,P2);a=q[m+20:m+32];c=a[0::2]-1j*a[1::2];amp=np.abs(c);ph=np.angle(c)/2/np.pi;e=np.sqrt(np.diag(C))[m+20:m+32];b=q[m:m+20];b1=np.abs(b[0::2]-1j*b[1::2]);pr=np.angle(b[2]-1j*b[3])/2/np.pi
            curve=H(np.linspace(0,1,200)*P2,P2,6)@a;out.append((s,tt.mean(),amp,ph,e,np.ptp(curve),cr,pr))
            if kind=='pdc' or s in(9,61,69,96):print('  s%d BTJD %.0f crowd %.2f | 0.6456 d: amplitudes (%%) %s phase(1) %.3f phase(2) %.3f p-p %.2f%% | err %.3f%% | 0.4113 d main amp %.2f%%'%(s,tt.mean(),cr,(100*amp[:4]).round(3),ph[0],ph[1],100*np.ptp(curve),100*e[0]*len(tt)**.0,100*b1[1]))
        np.save(f'out/k177_{kind}.npy',np.array([(o[0],o[1],*o[2],*o[3],*o[4],o[5],o[6],o[7]) for o in out]))
