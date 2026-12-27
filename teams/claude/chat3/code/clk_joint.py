"""joint k of all pulsations of a star, with resampled sectors and shuffled delays"""
import pickle,sys,numpy as np
from kfit import *
def J(d,modes=None,nb=300,ns=500,ks=np.arange(-6,6.001,.05),seed=1):
    g,x,o,er=prep(d);K,sn=good(d);K=[k for k in K if modes is None or k in modes];rng=np.random.default_rng(seed);n=g.sum()
    def tot(idx,oo):      # mean chi2-like loss over modes, each mode with its own frequency step and constant
        L=0
        for k in K:
            ok=(sn[g][:,k]>4)[idx]
            if ok.sum()<6:continue
            z=d['Z'][g][:,k][idx][ok];s=d['E'][g][idx][ok]/abs(z);s=np.sqrt(s**2+.05**2);w=(1/s**2).sum();c,_=coh(d['F'][k],z/abs(z),d['E'][g][idx][ok]/abs(z),x[idx][ok],oo[idx][ok],ks);L=L+2*w*(1-c)
        return L
    a=np.arange(n);L=tot(a,o);k0=ks[L.argmin()];B=[ks[tot(np.sort(rng.integers(0,n,n)),o).argmin()] for _ in range(nb)];S=[]
    for _ in range(ns):S.append(tot(a,rng.permutation(o)).min())
    h=lambda i:ks[tot(i,o).argmin()]
    at=lambda v:L[abs(ks-v).argmin()]
    return dict(k=k0,L=L.min(),L0=at(0),Lp=at(1),Lm=at(-1),lo=np.percentile(B,.5),hi=np.percentile(B,99.5),sd=np.percentile(B,[16,84]),p=np.mean(np.array(S)<=L.min()),halves=(h(a[:n//2]) if n>=12 else None,h(a[n//2:]) if n>=12 else None,h(a[::2]) if n>=12 else None,h(a[1::2]) if n>=12 else None),n=n,nm=len(K),ptp=np.ptp(o),er=np.median(er),nf=2*n*0+sum((sn[g][:,k]>4).sum() for k in K))
if __name__=='__main__':
    for t in sys.argv[1:]:
        if 'S' not in pickle.load(open(f'res/{t}.pkl','rb')):print(t,'no pulsation or timing');continue
        d=pickle.load(open(f'res/{t}.pkl','rb'));r=J(d,ns=300,nb=200);print(t,'P %.4f'%d['P'],'n%d modes %d points %d | delays %.0f s err %.1f | k %.2f (68%% %.2f %.2f; 99%% %.2f %.2f) | loss best %.0f k0 %.0f k+1 %.0f k-1 %.0f | shuffles as good %.3f | halves %s'%(r['n'],r['nm'],r['nf'],r['ptp'],r['er'],r['k'],*r['sd'],r['lo'],r['hi'],r['L'],r['L0'],r['Lp'],r['Lm'],r['p'],[None if v is None else round(float(v),2) for v in r['halves']]),flush=True)
