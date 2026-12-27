from two import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
P1,T1=np.load('p1_350622185.npy'); P2,T2=2.620498,2996.144; D=load('350622185')
R=clean(D,P1,T1,P2,T2,w=3.0,half2=.07); t=np.concatenate([R[s][0] for s in R]); r=np.concatenate([R[s][1] for s in R]); sg=np.concatenate([np.full(len(R[s][0]),R[s][2]) for s in R]); S=np.concatenate([np.full(len(R[s][0]),s) for s in R]); k=np.abs(r)<.05; t,r,sg,S=t[k],r[k],sg[k],S[k]
# refine P2,T2: V shape fit by grid on chi2
def ph(P,T): return ((t-T)/P+.5)%1-.5
def dip(x,w=.0375): return np.clip(1-np.abs(x)/w,0,None)
best=min(((((r+0.0052*dip(ph(P,T)*P))/sg)**2).sum(),P,T) for P in P2+np.linspace(-6e-5,6e-5,25) for T in T2+np.linspace(-.006,.006,13)); print('best P %.6f T %.4f'%best[1:]); P2,T2=best[1:]
p=ph(P2,T2)
def depth(c,sel,w=.0375): # dip depth at phase c with local line
    x=((p-c+.5)%1-.5)*P2; q=sel&(np.abs(x)<.2); A=np.c_[np.ones(q.sum()),x[q],x[q]**2,-dip(x[q],w)]/sg[q][:,None]; C=np.linalg.inv(A.T@A); b=C@(A.T@(r[q]/sg[q])); res=(r[q]/sg[q]-A@b); return b[3],np.sqrt(C[3,3])
yr={'2018-19':S<=13,'2023':(S>=61)&(S<=68),'2025':S>=87}
for n,q in yr.items(): a,b=depth(0,q),depth(.5,q); print(n,'main %.0f+-%.0f ppm  second %.0f+-%.0f ppm'%(1e6*a[0],1e6*a[1],1e6*b[0],1e6*b[1]))
al=np.ones(len(t),bool); g=np.arange(.08,.93,.01); c=np.array([depth(x,al)[0] for x in g]); s=depth(.5,al); print('second dip at .5: %.0f+-%.0f ppm; other phases: median %.0f, 95%% %.0f, max %.0f at %.2f; share as deep %.3f'%(1e6*s[0],1e6*s[1],1e6*np.median(c),1e6*np.quantile(c[np.abs(g-.5)>.03],.95),1e6*c.max(),g[c.argmax()],(c[np.abs(g-.5)>.03]>=s[0]).mean()))
n=np.round((t-T2)/P2).astype(int); print('odd/even main: %.0f %.0f ppm'%tuple(1e6*depth(0,n%2==i)[0] for i in(0,1)))
# main dip against phase of pair 1 (dilution check: depth relative to total light, when pair 1 is in eclipse the dip fraction should grow)
p1=((t-T1)/P1)%1; ne=np.unique(n); O=[]
for m in ne:
    q=(n==m)&(np.abs(p*P2)<.12)
    if q.sum()<60 or (np.abs(p[q]*P2)<.02).sum()<15: continue
    x=p[q]*P2; A=np.c_[np.ones(q.sum()),x,-dip(x)]; b,*_=np.linalg.lstsq(A,r[q],rcond=None); O.append((m,((T2+m*P2-T1)/P1)%1,b[2],np.std(r[q]-A@b)/np.sqrt((A[:,2]**2).sum())))
O=np.array(O); print('single dips',len(O))
for lo,hi,nm in ((-.06,.06,'during main eclipse of pair 1'),(.44,.56,'during second eclipse of pair 1'),(.1,.4,'between'),(.6,.9,'between 2')):
    z=((O[:,1]+.5)%1-.5) if lo<0 else O[:,1]; q=(z>lo)&(z<hi); print('  %-34s n=%d median depth %.0f ppm +- %.0f'%(nm,q.sum(),1e6*np.median(O[q,2]),1e6*1.25*O[q,2].std()/np.sqrt(max(q.sum(),1))))
f,a=plt.subplots(3,1,figsize=(11,12)); 
for z,(lo,hi,nb,yl) in zip(a,((-.5,.5,200,None),(-.05,.05,80,None),(.45,.55,60,(-.0012,.0008)))):
    pp=p if lo<0 else p%1; e=np.linspace(lo,hi,nb+1); i=np.digitize(pp,e)-1; m=np.array([r[i==j].mean() if (i==j).sum()>5 else np.nan for j in range(nb)]); z.plot((e[1:]+e[:-1])/2,m*1e6,'.-'); z.grid(alpha=.3)
    if yl: z.set_ylim(-900,900)
plt.savefig('shape_a.png',dpi=55); np.save('p2_350622185.npy',[P2,T2])
