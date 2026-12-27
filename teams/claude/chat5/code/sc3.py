# steps 1 and 2: which multiple k of the eclipse delay makes every pulsation a steady clock? No cycle counting.
import sys,pickle;sys.path.insert(0,'code')
from sc1 import *
def modes(o,snr=8,nmax=16):
    F=o['F'];P2=2*o['P'];out=[]
    for f,a in F[np.argsort(-F[:,1])]:
        if any(abs(f-g)<.07 for g,_ in out):continue
        out.append((f,a))
    return np.array(out)[:nmax]
def amps(t,x,f,tr=None):
    """complex amplitudes at the middle of the data, with errors"""
    tm=t.mean();ph=2*np.pi*np.outer(t-tm,f);A=np.c_[np.cos(ph),np.sin(ph),np.ones(len(t))];q=lstsq(A,x,rcond=None)[0];r=x-A@q;s=1.4826*np.median(abs(r));k=abs(r)<5*s;q=lstsq(A[k],x[k],rcond=None)[0];r=x[k]-A[k]@q;n=len(f);C=np.linalg.inv(A[k].T@A[k])
    # red noise: errors from the scatter of 1-day pieces would be noisy; use white noise times 1.5, scaled later by the fit itself
    return q[:n]-1j*q[n:2*n],np.sqrt(np.diag(C)[:n])*r.std()*1.5,tm
KS=np.arange(-6,6.0001,.05);DF=np.arange(-.004,.00401,.00002)
def chi(c,s,T,f,e,ks=KS,df=DF,perm=None):
    """chi2 per k for one mode: constant amplitude, free phase, free frequency"""
    w=1/s**2;T0=T.mean();B=np.exp(-2j*np.pi*np.outer(df,T-T0));L=np.exp(2j*np.pi*f*np.outer(ks,e));Z=(c*w)*np.exp(-2j*np.pi*f*(T-T0))*L;G=np.abs(Z@B.T)**2/w.sum();return (abs(c)**2*w).sum()-G.max(1),df[G.argmax(1)]
def total(C,S,T,F,e,ks=KS,scale=None):
    X=np.array([chi(C[:,m],S[:,m],T,F[m],e,ks)[0] for m in range(len(F))]);return X
if __name__=='__main__':
    for t in map(int,sys.argv[1:]):
        for v in('pdc','sap'):
            o=pickle.load(open(f'out/sc2_{t}_{v}.pkl','rb'));M=modes(o);F=M[:,0]
            if v=='pdc':F0=F
            else:F=F0
            # refine frequencies with all sectors incoherently
            D=[amps(r[1],o['rs'][i],F) for i,r in enumerate(o['R'])];C=np.array([d[0] for d in D]);S_=np.array([d[1] for d in D]);T=np.array([d[2] for d in D]);e=o['e']
            use=(abs(C)/S_).mean(0)>4;C,S_,Fu=C[:,use],S_[:,use],F[use];nd=2*len(T)-3
            X=total(C,S_,T,Fu,e);jit=np.maximum(X.min(1)/nd,1);Xn=X/jit[:,None];sm=Xn.sum(0);j=sm.argmin();kf=np.arange(KS[j]-.3,KS[j]+.3,.002);Xf=np.array([chi(C[:,m],S_[:,m],T,Fu[m],e,kf)[0]/jit[m] for m in range(len(Fu))]);sf=Xf.sum(0);jj=sf.argmin();k=kf[jj];red=max(sf[jj]/(nd*len(Fu)-1),1);w=kf[sf-sf[jj]<red];at=lambda q:sm[np.argmin(abs(KS-q))]-sf[jj]
            print(t,v,len(Fu),'pulsations; best k %.3f (%.3f to %.3f)'%(k,w[0],w[-1]),'| cost of k=0: %.0f, k=+1: %.0f, k=-1: %.0f, next best away from it: %.0f (k=%.2f)'%(at(0),at(1),at(-1),np.where(abs(KS-k)>.5,sm,np.inf).min()-sf[jj],KS[np.where(abs(KS-k)>.5,sm,np.inf).argmin()]),'| misfit per dof %.2f'%(sf[jj]/(nd*len(Fu)-1)))
            for m in range(len(Fu)):
                x=X[m]/jit[m];a=np.array([chi(C[:,m],S_[:,m],T,Fu[m],e,np.arange(-4,4,.01))[0]])[0]/jit[m];kk=np.arange(-4,4,.01);b=a.argmin();ww=kk[a-a[b]<1];print('   f %.3f amp %.3f ppt S/N %.0f k alone %.2f (%.2f to %.2f), common k costs %.1f, k=0 costs %.0f, jitter %.1f'%(Fu[m],1e3*abs(C[:,m]).mean(),(abs(C)/S_).mean(0)[m],kk[b],ww[0],ww[-1],a[np.argmin(abs(kk-k))]-a[b],a[np.argmin(abs(kk))]-a[b],jit[m]))
            if v=='pdc':
                rng=np.random.default_rng(3);g=sm[np.argmin(abs(KS))]-sm.min();n=0;G=[]
                for q in range(300):
                    s=(total(C,S_,T,Fu,e[rng.permutation(len(e))])/jit[:,None]).sum(0);G.append(s.min());n+=s.min()<=sm.min()
                print('   shuffled delays: as good %d of 300; best shuffled misfit %.0f, real %.0f, k=0 %.0f'%(n,min(G),sm.min(),sm[np.argmin(abs(KS))]));pickle.dump(dict(k=k,F=Fu,C=C,S=S_,T=T,e=e,KS=KS,sm=sm,Xn=Xn,G=G,jit=jit),open(f'out/sc3_{t}.pkl','wb'))
