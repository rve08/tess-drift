# four-star candidates: collect light per sector, plot
import sys,glob,os;sys.path.insert(0,'code')
import numpy as np
from numpy.linalg import lstsq
ST={250119205:(2.42668,1601.8218,5.09705,1601.5004),140328928:(2.3,1492.7755,2.6959,1493.2241),309025182:(1.40138,1547.7899,1.68042,1548.1386),207137124:(.99513,1354.9037,32.15522,1379.1547),439511833:(6.59453,1548.0668,11.04821,1552.4717),273919067:(2.1394,1716.8591,3.1915,1754.0996)}
RD={int(l.split()[0]):tuple(map(float,l.split()[1:])) for l in open('stars_c.txt')}
def load(t):
    R={}
    for f in glob.glob(f'cut/{t}_*.fits'):
        from cut_lc import load as cl,clean
        s=int(f.split('_')[-1][:-5]);T,F,xy,w=cl(f,*RD[t]);y,_,_,bg=clean(T,F,xy,1.8);g=np.isfinite(y)&(abs(bg-np.median(bg))<8*1.48*np.median(abs(bg-np.median(bg))));R[s]=('cut',T[g],y[g])
    for k in('qlp','spoc'):
        for f in glob.glob(f'ffi/{t}_{k}_*.npz'):d=np.load(f);R[int(f.split('_')[-1][:-4])]=(k,d['t'],d['f'].astype(float))
    for f in glob.glob(f'lc4/{t}_*.npz'):d=np.load(f);R[int(f.split('_')[-1][:-4])]=('2min',d['t'],d['f'].astype(float))
    out=[]
    for s in sorted(R):
        k,T,y=R[s];o=np.argsort(T);T,y=T[o],y[o]/np.nanmedian(y);g=np.isfinite(y)
        ex=np.median(np.diff(T))
        if ex<.0035:   # bin to 10 min
            b=np.floor(T[g]*144).astype(int);u,i=np.unique(b,return_inverse=True);c=np.bincount(i);T,y=np.bincount(i,T[g])/c,np.bincount(i,y[g])/c;ex=1/144
        else:T,y=T[g],y[g]
        out.append((s,k,T,y,ex))
    return out
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    for t in map(int,sys.argv[1:]) if len(sys.argv)>1 else ST:
        L=load(t);PA,TA,PB,TB=ST[t];n=len(L);fig,ax=plt.subplots(n,1,figsize=(16,2.1*n))
        for a,(s,k,T,y,ex) in zip(ax,L):
            a.plot(T,y,'k.',ms=2);lo,hi=np.percentile(y,[.2,99.5]);a.set_ylim(lo-.01,hi+.005);a.set_ylabel(f'{s} {k}')
            for P,T0,c in((PA,TA,'b'),(PB,TB,'r')):
                for j in range(int((T[0]-T0)/P)-1,int((T[-1]-T0)/P)+2):
                    if T[0]<T0+j*P<T[-1]:a.axvline(T0+j*P,c=c,lw=.6)
        fig.tight_layout();fig.savefig(f'out/quad_{t}.png',dpi=50);plt.close(fig);print(t,[(l[0],l[1]) for l in L])
