# step 5, star (a): does Gaia's light centre slide during eclipses, and what light share does that give?
import sys;sys.path.insert(0,'code')
import slide;from slide import *
slide.S_,slide.TIC='2274766275128228352','255921197'
V=load();ph=V[:,9];g=V[:,8];print('visits',len(V),'with brightness',np.isfinite(ph).sum(),'multipeak %d'%V[:,6].sum())
ok=np.isfinite(ph);V=V[ok];F=ph[ok]/np.nanmedian(np.sort(ph[ok])[len(ph[ok])//3:]);print('faint visits',np.sort(F)[:16].round(3),'scatter',(1.48*np.median(abs(F-np.median(F)))).round(4))
import pickle;o=pickle.load(open('out/sc2_255921197_pdc.pkl','rb'));P,T0=o['P'],o['T0'];p=((V[:,0]-T0)/P+.5)%1-.5
i=np.argsort(F)[:16];print('their eclipse phase (no light-travel correction)',p[i].round(3))
fl=.05;keep=np.ones(len(V),bool)
for it in range(8):
    m=M(V,F,fl,keep);cB,qB=m.best('slide',1040.,rho=(.63,1.37));r=m.slide(qB)[0];dof=keep.sum()-10;n=keep&(abs(r)<5)
    if (n==keep).all() and abs(cB/dof-1)<.03:break
    keep=n;fl=max(fl*np.sqrt(cB/dof),1e-4)
m=M(V,F,fl,keep);cB,qB=m.best('slide',1040.,rho=(.63,1.37));cA,qA=m.best('plain',1040.);print('noise %.3f mas, kept %d of %d; straight line %.0f, plain orbit %.0f (P %.0f e %.2f), slide %.0f (P %.0f e %.2f, f/m %.3f)'%(fl,keep.sum(),len(V),m.line,cA,np.exp(qA[0]),qA[1],cB,np.exp(qB[0]),qB[1],qB[3]))
mu=1/(1+1.64)
def fixed(rho):
    b=None
    for x in (qA,qB[:3]):
        q=least_squares(lambda q:m.slide([*q,rho])[0],x,x_scale=[.03,.1,.05],max_nfev=40);b=q.cost*2 if b is None else min(b,q.cost*2)
    return b
for f3 in np.r_[np.arange(.16,.70,.04),.24,.52]:print('  third star gives %.2f of the light (pair %.2f): misfit %.1f'%(f3,1-f3,fixed(f3/mu)))
rng=np.random.default_rng(1);k=np.where(keep)[0];G=[]
for j in range(200):
    F_=F.copy();F_[k]=F[rng.permutation(k)];mm=M(V,F_,fl,keep);G.append(cA-min(least_squares(lambda q:mm.slide(q)[0],[*qA,r0],x_scale=[.03,.1,.05,.1],max_nfev=20).cost*2 for r0 in(.63,1.37)))
print('gain by the slide: real %.1f, shuffled brightness median %.1f, 95%% %.1f, max %.1f'%(cA-cB,np.median(G),np.percentile(G,95),max(G)));np.savez('out/sc5.npz',V=V,F=F,keep=keep,fl=fl,qA=qA,qB=qB)
