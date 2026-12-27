import sys;sys.path.insert(0,'code')
import numpy as np,tce_lc as L
from gfold import rd
r=L.left(158635832);
P,T,Y,W=r[:4];T,Y,_=(np.concatenate([q[i] for q in L.flat(T,Y,W,1.2)]) for i in(0,1,2));print(P,T.min(),T.max(),np.nanstd(Y),np.nanmedian(Y))
best=[]
for p in np.arange(.80485,.80495,2e-7):
    x=2*np.pi*(T-2700)/p*2;c=np.cos(x);s=np.sin(x);A=np.hypot((Y*c).mean(),(Y*s).mean());best.append((A,p))
A,p=max(best);x=((T-2700)/p)%1;b=np.floor(x*80).astype(int);m=np.array([np.median(Y[b==k]) for k in range(80)]);print('P',p,'amp',A);z=np.argsort(m+0)[:8];print('deepest bins',sorted(((z+.5)/80).round(3)),m[z].round(5))
def score(f,hw=.03):
    k=abs(((x-f+.25)%.5)-.25)<hw;return Y[k].mean()
F=np.arange(0,.5,.002);f0=F[np.argmin([score(f) for f in F])];T0=2700+f0*p;print('eclipse phase',f0,'T0',T0)
P1=[(q,np.nanmean(Y[abs(((((T-T0)/p-q)+.5)%1)-.5)<.02])) for q in(0,.5)];print('depths %',[round(-100*b,3) for a,b in P1])
g=rd('158635832x');t,f,e=g.T;y=f/np.median(f);ph=((t-T0)/p)%1;d=abs(((ph+.25)%.5)-.25);i=np.argsort(y)[:9];print('faintest',[(round(y[j],3),round(ph[j],3)) for j in i]);dd=np.sort(d[i[:7]]);print('n',len(y),'within .04:',(d<.04).sum(),'mean inside',y[d<.04].mean(),'outside',y[d>=.04].mean(),np.sort(y[d>=.04])[:4])
rng=np.random.default_rng(1);s=(1-y[d<.04]).sum();c=0
for k in range(20000):
    dd=abs(((ph+rng.random()+.25)%.5)-.25);c+=(1-y[dd<.04]).sum()>=s
sh=0
for k in range(20000):sh+=(1-rng.permutation(y)[d<.04]).sum()>=s
print('random phase as good',c,'/20000; shuffled brightness',sh,'/20000')
np.savez('out/p158.npz',ph=ph,y=y,cx=(np.arange(80)+.5)/80,m=np.roll(m,0),x0=(f0),p=p,T0=T0)
