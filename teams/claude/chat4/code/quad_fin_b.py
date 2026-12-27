from two import *
P1,T1,Pc=np.load('b_par.npy'); D=load('298264838'); E=[]
for s,(t,y) in D.items():
    y=y/trend(t,y,6.); a=((t-T1)/P1)%1;c=((t-T1)/Pc)%1;m=np.ones(200);mc=np.ones(60)
    for _ in range(10): m=binmed(a,y/curve(c,mc),200);m/=np.median(m);mc=binmed(c,y/curve(a,m),60);mc/=mc.mean()
    F=curve(a,m);w=y/F-1;M=curve(c,mc)-1;n=np.round((t-T1)/P1).astype(int);x=(a+.5)%1-.5
    for k in np.unique(n):
        q=(n==k)&(np.abs(x)<.012)
        if q.sum()<25: continue
        l=(n==k)&(np.abs(x)<.2)&(np.abs(x)>.04); A=np.c_[M[q],np.ones(q.sum())]; b=(w[q]*M[q]).sum()/(M[q]**2).sum(); E.append((F[q].mean(),(w[q]*M[q]).sum(),(M[q]**2).sum()))
E=np.array(E);r=lambda I:E[I,1].sum()/E[I,2].sum();rng=np.random.default_rng(2);B=[r(rng.integers(0,len(E),len(E))) for _ in range(2000)];print('(b) %d eclipses, contact wave during main eclipse %.3f +- %.3f of normal, expected %.3f if separate light, below 1 if it were eclipsed too'%(len(E),r(np.arange(len(E))),np.std(B),1/E[:,0].mean()))
