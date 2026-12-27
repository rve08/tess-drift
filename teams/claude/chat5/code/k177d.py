# Star a alone: is the 0.6456 d wave of TESS (0.42% of the joint light, known phase) in its light? And star b with its poor points cut
import sys;sys.path.insert(0,'code')
from k177c import *
import contextlib
o=np.load('out/k177_pdc.npy')
# TESS phase of the half-period wave extrapolated to Gaia's dates with the period fitted to TESS
amp2,ph2=o[:,3],o[:,9]
def wave(t,P):x=4*np.pi*(t-2600)/P;return np.cos(x),np.sin(x)
for x in 'ab':
    d,ids=rd(x);t,f,e=d.T;y=f/np.median(f);s=e/np.median(f);k=np.ones(len(t),bool);best=None
    for nh in(3,4,5):
        k=(abs(y-np.median(y))<.3)
        for _ in range(12):
            A=fold(t,y,s,P1,nh) if x=='a' else np.ones((len(t),1));q=np.linalg.lstsq(A[k],y[k],rcond=None)[0];r=y-A@q;sg=1.4826*np.median(abs(r[k]));n=abs(r)<3.5*max(sg,.004)
            if (n==k).all():break
            k=n
        # joint fit with the 0.6456 d wave
        c,z=wave(t,P2);B=np.c_[A,c,z];q=np.linalg.lstsq(B[k],y[k],rcond=None)[0];r=y-B@q;sg=r[k].std(ddof=B.shape[1]);C=np.linalg.inv(B[k].T@B[k])*sg**2;a=np.hypot(q[-2],q[-1]);ea=np.sqrt((C[-1,-1]+C[-2,-2])/2)
        print('star',x,'harmonics',nh,'visits',k.sum(),'of',len(t),'left-over scatter %.2f%%'%(100*sg),'| 0.6456 d half-period wave %.2f +- %.2f%%, phase %.3f'%(100*a,100*ea,np.angle(q[-2]-1j*q[-1])/2/np.pi),end='')
        if x=='a':print(' | own wave of 0.4113 d: %.2f%%'%(100*np.hypot(q[3],q[4])))
        else:print()
# phase that TESS predicts for the same reference (T=2600, P2)
P=.6455515;x=np.angle(amp2*0+np.exp(2j*np.pi*(ph2)));R=np.load('out/k177_pdc.npy')
from k177 import load as L_,fit as F_
Z=[]
for ss,tt,yy,cr in L_():
    q,m,*_=F_(tt,yy,P1,P2,10,6);c=q[m+20:m+32];Z.append((tt.mean(),c[2]-1j*c[3]))
Z=np.array(Z);print('TESS: wave %.3f%% phase at reference %.3f (spread %.3f)'%(100*abs(Z[:,1].mean()),np.angle(Z[:,1].mean())/2/np.pi,np.std(np.angle(Z[:,1])/2/np.pi)))
