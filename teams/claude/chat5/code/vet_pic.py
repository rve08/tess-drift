# raw light on the listed period and on the extra period, then the leftover on extra period and its double
import sys;sys.path.insert(0,'code')
import json,numpy as np
import tce_lc as L
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
def binf(t,y,p,t0,n):
    i=np.minimum(((((t-t0)/p)%1)*n).astype(int),n-1);return (np.arange(n)+.5)/n,np.array([np.median(y[i==k]) if (i==k).sum()>2 else np.nan for k in range(n)])
def row(ax,t,p,t0):
    r=L.left(t);P,T,Y,W,S,(xa,ya)=r;T0=L.ST[t][5];F=L.flat(T,Y,W,max(1.5,min(3.,1.5*p)));tt,zz=(np.concatenate([f[i] for f in F]) for i in(0,1))
    for a,(x,y,q,z,n,lab) in zip(ax,((xa,ya-1,P,T0-.25*P,150,f'TIC {t} raw, listed {P:.4f} d'),(xa,ya-1,p,t0-.25*p,150,f'raw, extra {p:.4f} d'),(tt,zz,p,t0-.25*p,100,'leftover, extra'),(tt,zz,2*p,t0-.25*2*p,140,'leftover, 2x extra'))):
        u,v=binf(x,y,q,z,n);a.plot(u,100*v,'.-',ms=3,lw=.8);a.set_title(lab,fontsize=9);a.tick_params(labelsize=7)
if __name__=='__main__':
    J=json.loads(sys.argv[1]);fig,ax=plt.subplots(len(J),4,figsize=(17,2.5*len(J)),squeeze=False)
    for a,(t,p,t0) in zip(ax,J):
        try:row(a,t,p,t0)
        except Exception as e:print(t,repr(e)[:100])
    fig.tight_layout();fig.savefig(sys.argv[2],dpi=62)
