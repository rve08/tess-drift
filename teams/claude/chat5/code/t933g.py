import sys;sys.path.insert(0,'code')
import numpy as np
from gfold import rd
PA,TA,sA,PB,TB,sB=np.load('out/t933.npy')
g=rd('93373156x');t,f,e=g.T;y=f/np.median(f);h=lambda P,T:(((t-T)/P+.5)%1-.5)*P*24
W=1.7
for n,P,T in(('A main',PA,TA),('A second',PA,TA+sA*PA),('B main',PB,TB),('B second',PB,TB+sB*PB)):
    k=abs(h(P,T))<W;print(n,k.sum(),'visits inside +-%.1f h:'%W,sorted(zip(h(P,T)[k].round(1),y[k].round(3))))
m=(abs(h(PA,TA))<W)|(abs(h(PB,TB))<W);print('outside: n',(~m).sum(),'robust scatter',1.48*np.median(abs(y[~m]-np.median(y[~m]))),'min',np.sort(y[~m])[:4])
v=y[m].mean()
rng=np.random.default_rng(1);c=0;best=[]
for k in range(20000):
    a,b=rng.random(2);q=(abs(h(PA,TA+a*PA))<W)|(abs(h(PB,TB+b*PB))<W);best.append((q.sum(),(1-y[q]).sum()))
s=(1-y[m]).sum();print('light missing at predicted times %.3f; random clocks as good: %d of 20000'%(s,(np.array(best)[:,1]>=s).sum()))
