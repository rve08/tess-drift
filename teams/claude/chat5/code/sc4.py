# step 3 (leftover eclipse light, planted fakes) and step 4 (pulse strength in eclipse)
import sys,pickle;sys.path.insert(0,'code')
from sc1 import *
import sc2,sc3
from sc3 import *
def verdict(C,S_,T,F,e,name):
    nd=2*len(T)-3;X=total(C,S_,T,F,e);jit=np.maximum(X.min(1)/nd,1);sm=(X/jit[:,None]).sum(0);j=sm.argmin();kf=np.arange(KS[j]-.3,KS[j]+.3,.002);sf=sum(chi(C[:,m],S_[:,m],T,F[m],e,kf)[0]/jit[m] for m in range(len(F)));jj=sf.argmin();w=kf[sf-sf[jj]<max(1,sf[jj]/(nd*len(F)-1))];print('  %-42s k %.3f (%.3f to %.3f), cost of k=0: %.0f'%(name,kf[jj],w[0],w[-1],sm[np.argmin(abs(KS))]-sf[jj]),flush=True);return kf[jj]
for t in map(int,sys.argv[1:]):
    o=pickle.load(open(f'out/sc2_{t}_pdc.pkl','rb'));Q=pickle.load(open(f'out/sc3_{t}.pkl','rb'));F,e,P,T0,hw=Q['F'],o['e'],o['P'],o['T0'],sc2.HW[t];P2=2*P;R=o['R'];print(t)
    # a) outside the eclipses only, pair removed by a fold of each sector by itself
    D=[];D2=[]
    for i,r in enumerate(R):
        u=(((r[1]-T0-e[i])/P+.5)%1)-.5;ph=((r[1]-T0-e[i])/P2)%1;tr=o['tr'][i];b=r[2]/(tr@lstsq(tr,r[2]-(np.interp(ph,o['cx'],o['tpl'],period=1)-1),rcond=None)[0]);k=abs(u)>hw*1.1
        f0=S(r[1],o['F'][:,0]);pu=f0@lstsq(np.c_[f0,np.ones(len(b))],o['rs'][i],rcond=None)[0][:-1]
        cx,m=fold(ph,b-pu,None,150);z=b-np.interp(ph,cx,m,period=1);D.append(amps(r[1][k],z[k],F))
        cx,m=fold(ph,b,None,150);z=b-np.interp(ph,cx,m,period=1);D2.append(amps(r[1][k],z[k],F))
    A=lambda D:(np.array([d[0] for d in D]),np.array([d[1] for d in D]),np.array([d[2] for d in D]))
    verdict(*A(D),F,e,'outside eclipses, sector fold');verdict(*A(D2),F,e,'same, pulses not taken out before the fold')
    # sine waves instead of folds
    D3=[]
    for i,r in enumerate(R):
        n=24;X=np.c_[o['tr'][i],H(r[1],P2,n,T0+e[i]),S(r[1],o['F'][:,0])];q=lstsq(X,r[2],rcond=None)[0];m=o['tr'][i].shape[1]+2*n;z=r[2]-X[:,:m]@q[:m];u=(((r[1]-T0-e[i])/P+.5)%1)-.5;k=abs(u)>hw*1.1;D3.append(amps(r[1][k],z[k],F))
    verdict(*A(D3),F,e,'outside eclipses, pair as 24 sine waves')
    # b) planted steady pulses, whole pipeline again
    a=abs(Q['C']).mean(0);top=np.argsort(-a)[:5];rng=np.random.default_rng(5);pl=[(F[j]+.31,a[j],rng.random()*6.28) for j in top];o2=sc2.run(t,plant=pl);Fp=np.array([p[0] for p in pl]);al=np.r_[F,Fp];D=[amps(r[1],o2['rs'][i],al) for i,r in enumerate(o2['R'])];C,S_,T=A(D);n=len(F);verdict(C[:,n:],S_[:,n:],T,Fp,o2['e'],'PLANTED pulses with k = 0');verdict(C[:,:n],S_[:,:n],T,F,o2['e'],'real ones in the same run')
    # c) strength in light units against eclipse phase
    f0=o['F'][:,0];U=[];Z=[];M=[]
    for i,r in enumerate(R):
        u=(((r[1]-T0-e[i])/P2+.25)%1)-.25;x=o['rs'][i];k=(abs(((u+.25)%.5)-.25)>hw*.55);X=S(r[1],f0);q=lstsq(np.c_[X,np.ones(len(x))][k],x[k],rcond=None)[0];U.append(u);Z.append(x);M.append(X@q[:-1])
    U,Z,M=map(np.concatenate,(U,Z,M));day=np.concatenate([np.floor(r[1]/P2) for r in R])
    def st(k):
        d=day[k];z,m=Z[k],M[k];n=np.unique(d);ix=np.searchsorted(n,d);a=np.bincount(ix,z*m);b=np.bincount(ix,m*m);s=a.sum()/b.sum();g=(a-s*b);return s,np.sqrt((g**2).sum())/b.sum()
    tp=lambda k:1-np.interp(U[k]%1,o['cx'],o['tpl'],period=1).mean()
    for n,c in(('eclipse A',0.),('eclipse B',.5)):
        for h in(.35,.18):
            k=abs(U-c)<hw/2*h;print('  strength in %s (inner %.0f%%): %.4f +- %.4f, mean depth %.2f%%'%(n,100*h,*st(k),100*tp(k)))
    k=(abs(((U+.25)%.5)-.25)>hw*.6);print('  outside: %.4f +- %.4f'%st(k))
