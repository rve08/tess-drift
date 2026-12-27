"""rules 4-6 of RULE_second_clock_wide.md"""
import pickle,glob,sys,os,numpy as np
KS=np.arange(-6,6.001,.05)
def prep(d):
    S=d['S'];oc=d['oc'];g=np.array([s in oc for s in S]);x=d['T'][g];o=np.array([oc[s] for s in S[g]])
    c=np.polyfit(x-x.mean(),o,1);o=o-np.polyval(c,x-x.mean());er=np.array([d['er'][s] for s in S[g]]);return g,x,o,er
def coh(f,z,s,x,o,ks=KS,idx=None):
    """z: unit phases rel. to exp(2 pi i f (t-tm)); returns best coherence per k over small frequency corrections"""
    w=1/(s**2+.05**2);x=x-x.mean();span=np.ptp(x);df=np.arange(-.012,.012,.1/span);z0=z*np.exp(-2j*np.pi*((f*x)%1));A=np.exp(-2j*np.pi*np.outer(df,x))*(w*z0)[None]
    B=np.exp(2j*np.pi*f/86400*np.outer(o,ks));R=abs(A@B)/w.sum();return R.max(0),df[R.argmax(0)]
def good(d):
    sn=abs(d['Z'])/d['E'][:,None];return [k for k in range(len(d['F'])) if (sn[:,k]>6).sum()>=7],sn
def star(d,nsh=500,seed=0):
    g,x,o,er=prep(d);K,sn=good(d);out=[];rng=np.random.default_rng(seed)
    for k in K:
        q=g&(sn[:,k]>4);m=q[g];f=d['F'][k];z=d['Z'][q,k];s=d['E'][q]/abs(z);z=z/abs(z);xx,oo=x[m],o[m]
        if m.sum()<7:continue
        c,df=coh(f,z,s,xx,oo);i=int(c.argmax());at=lambda v:c[int(abs(KS-v).argmin())]
        sh=np.array([coh(f,z,s,xx,rng.permutation(oo),KS[::2])[0].max() for _ in range(nsh)]) if nsh else np.zeros(1)
        near=KS[c>c.max()-.02];out.append(dict(f=f,n=int(m.sum()),amp=1e3*float(np.median(abs(d['Z'][q,k]))),sn=float(np.median(sn[q,k])),k=float(KS[i]),c=float(c[i]),c0=at(0),c1=at(1),cm1=at(-1),pshuf=float((sh>=c[i]).mean()),cyc=float(np.ptp(oo)*f/86400),ci=c))
    return out,float(np.ptp(o)),float(np.median(er))
if __name__=='__main__':
    R={}
    for fn in sorted(glob.glob('res/*.pkl')):
        d=pickle.load(open(fn,'rb'))
        if not d.get('F') or 'oc' not in d or not good(d)[0]:continue
        r,p,e=star(d,200)
        if not r:continue
        R[d['tic']]=(r,p,e);print('==',d['tic'],d['src'],'P %.4f'%d['P'],'eclipse delays ptp %.0f s err %.0f'%(p,e))
        for m in r:print('   f %.4f n%d amp %.2f ppt sn %.0f | shift over range %.2f cycles | k %.2f coh %.3f; c0 %.3f c+1 %.3f c-1 %.3f; shuffles as good %.3f'%(m['f'],m['n'],m['amp'],m['sn'],m['cyc'],m['k'],m['c'],m['c0'],m['c1'],m['cm1'],m['pshuf']))
    pickle.dump(R,open('kfit.pkl','wb'));print(len(R))
