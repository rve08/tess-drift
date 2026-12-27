# 1-kill-second-clocks, step 0: clean light, pulsations, own eclipse delays. usage sc1.py TIC P
import sys,glob,pickle;sys.path.insert(0,'code')
import numpy as np
from numpy.linalg import lstsq
from k177 import trend,blocks
STAR={255921197:(.8892865,1901.2330),202490797:(1.69623215,1685.36269)}
def load(t,sap=False):
    R=[]
    for f in sorted(glob.glob(f'lc4/{t}_*.npz'),key=lambda x:int(x.split('_')[-1][:-4])):
        d=np.load(f);a,y=d['t'],(d['sap'] if sap else d['f']).astype(float);g=np.isfinite(a)&np.isfinite(y);a,y=a[g],y[g]/np.median(y[g]);k=np.zeros(len(a),bool)
        for p,q in blocks(a):k[p:q]=1
        R.append((int(d['meta'][0]),a[k],y[k],float(d['meta'][3])))
    return R
def H(t,P,n,T0=2600.):x=2*np.pi*(t-T0)/P;return np.stack([g(k*x) for k in range(1,n+1) for g in(np.cos,np.sin)],1)
def S(t,f,T0=2600.):x=2*np.pi*np.outer(t-T0,f);return np.concatenate([np.cos(x),np.sin(x)],1)
def fold(ph,y,w,n):
    i=np.minimum((ph*n).astype(int),n-1);c=(np.arange(n)+.5)/n;m=np.array([np.median(y[i==k]) if (i==k).sum()>2 else np.nan for k in range(n)]);g=np.isfinite(m);return c,np.interp(c,c[g],m[g],period=1)
def peri(t,y,fmax,os=6):
    """fast periodogram on a 4-minute grid"""
    dt=4/1440;n=int(np.ptp(t)/dt)+2;i=((t-t[0])/dt).astype(int);c=np.bincount(i,minlength=n);g=np.bincount(i,y-y.mean(),n)/np.maximum(c,1);N=int(2**np.ceil(np.log2(n*os)));F=np.abs(np.fft.rfft(g,N))/max((c>0).sum(),1)*2;f=np.fft.rfftfreq(N,dt);k=f<fmax;return f[k],F[k]
if __name__=='__main__':
    t=int(sys.argv[1]);P,T0=STAR[t];R=load(t);print(t,'sectors',[(r[0],round(r[3],3)) for r in R])
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    s,a,y,c=R[0];fig,ax=plt.subplots(3,1,figsize=(15,10));ax[0].plot(a,y,',');T=np.concatenate([r[1] for r in R]);Y=np.concatenate([r[2] for r in R]);ph=((T-T0)/P)%1;cx,m=fold(ph,Y,None,400);ax[1].plot(ph[::20],Y[::20],',');ax[1].plot(cx,m)
    r=Y-np.interp(ph,cx,m,period=1);k=slice(None)
    A=np.zeros(1);
    for s_,a_,y_,_ in R:
        z=y_-np.interp(((a_-T0)/P)%1,cx,m,period=1);z=z-trend(a_)@lstsq(trend(a_),z,rcond=None)[0];f,F=peri(a_,z,60);A=F**2 if len(A)==1 else A+np.interp(np.linspace(0,60,20000),f,F)**2 if len(A)==20000 else np.interp(np.linspace(0,60,20000),f,F)**2
    ax[2].plot(np.linspace(0,60,len(A)),1e3*np.sqrt(A/len(R)));ax[2].set_ylabel('ppt');fig.savefig(f'out/sc1_{t}.png',dpi=55);print('min',m.min(),'second',m[(cx>.3)&(cx<.7)].min())
