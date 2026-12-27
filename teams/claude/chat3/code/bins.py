from asassn import *
import sys
harm=int(sys.argv[1]) if len(sys.argv)>1 else 2;W_=float(sys.argv[2]) if len(sys.argv)>2 else 125.
d=load();F=Fit(d,harm=harm)
edges=np.arange(F.T.min(),F.T.max()+W_,W_);ib=np.digitize(F.T,edges)-1;u=[i for i in range(len(edges)) if (ib==i).sum()>=60];
keep=np.isin(ib,u);C=np.array([(ib==i)*1. for i in u]).T
F.setnoise(C);x=F.solve(C,x0=[0]*len(u));b=F.boot(C,150,x0=x);er=.5*(np.percentile(b,84,0)-np.percentile(b,16,0))
pr=np.array([wave(F.T[ib==i],J).mean() for i in u]);tb=np.array([F.T[ib==i].mean() for i in u]);bd=np.array([F.band[ib==i][0] for i in u]);n=np.array([(ib==i).sum() for i in u])
o=((tb-T0)/P0+.5)%1-.5
# TESS sector values near the same time (GPT's measured primary O-C minus its linear part)
c=J['C'][0];ty=y-DT(t,J['q'],sec)[:,:3]@c[:3]
print(' BTJD  phase band   n  measured  +-   predicted   diff  | TESS measured nearby')
for i in range(len(u)):
    k=np.abs(t-tb[i])<W_/2;print('%6.0f %6.2f  %s %5d  %7.0f %5.0f   %7.0f  %6.0f  | %s'%(tb[i],o[i],bd[i],n[i],x[i],er[i],pr[i],x[i]-pr[i],'%.0f (%d)'%(ty[k].mean(),k.sum()) if k.any() else '-'))
for nme,mod in Mo.items():
    q_=np.array([wave(F.T[ib==i],mod).mean() for i in u]);r=[]
    for B in 'gV':
        k=bd==B;w=1/er[k]**2;r.append(np.sum(w*(x[k]-q_[k]))/w.sum())
    off=np.where(bd=='g',r[0],r[1]);print(nme,'chi2 %.1f for %d bins'%(np.sum(((x-q_-off)/er)**2),len(u)-2))
off=np.array([np.average(x[bd==B],weights=1/er[bd==B]**2) for B in bd]);print('no wave chi2 %.1f'%np.sum(((x-off)/er)**2))
np.savez(f'bins{harm}.npz',tb=tb,x=x,er=er,pr=pr,band=bd,o=o)
