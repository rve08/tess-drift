"""Where does the ASAS-SN excess come from? Every variant is printed, none is dropped."""
from asassn import *
import sys
sd=lambda a:.5*(np.percentile(a,84,0)-np.percentile(a,16,0))
def go(label,d,harm=2,n=60,only=None):
    F=Fit(d,harm=harm)
    if only is not None:                      # use one eclipse type only: hide points near the other one
        q=((F.ph0-(0 if only=='s' else ps))+.5)%1-.5;k=np.abs(q)>.085;F=Fit(tuple(a[k] for a in d),harm=harm)
    C=np.hstack([F.B,(F.w*~F.gap)[:,None],(F.w*F.gap)[:,None]]);F.setnoise(C);x=F.solve(C);b=F.boot(C,n,x0=x)
    C1=np.hstack([F.B,F.w[:,None]]);x1=F.solve(C1);b1=F.boot(C1,n,x0=x1)
    print('%-26s n %4d  k_out %.2f+-%.2f  k_gap %.2f+-%.2f  k_all %.2f+-%.2f'%(label,len(F.T),x[-2],sd(b)[-2],x[-1],sd(b)[-1],x1[-1],sd(b1)[-1]),'offset',np.round(x[:-2]),'depth',np.round(F.depth.ravel(),2),flush=True)
d=load();T,m,band,cam,bl=d
def sub(k):return tuple(a[k] for a in d)
which=sys.argv[1]
if which=='a':
    go('as planned',d)
    for c in('bj','bF','bn','bf'):go('camera '+c,sub(cam==c))
    go('without bn',sub(cam!='bn'))
    go('primary only',d,only='p');go('secondary only',d,only='s')
else:
    go('no harmonics',d,harm=0);go('1 harmonic',d,harm=1);go('3 harmonics',d,harm=3)
    go('blocks of 365 d',load(block=365.));go('blocks of 90 d',load(block=90.))
    go('strict quality mask',load(mask=0x1F7F));go('loose quality mask',load(mask=0x17))
    e=(T<1930);go('before BTJD 1930',sub(e));go('after BTJD 1930',sub(~e))
