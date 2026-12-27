import csv,numpy as np
from scipy.optimize import least_squares
P,T0=8.809943,2747.8361;z=np.load('z.npz');t,y,s=z['t'],z['y'],z['s']
def tri(x,h,w):return h*np.clip(1-(np.abs(x)/w)**1.6,0,None)
def f(q):P_,T_,d1,d2,ph,w=q;p=((t-T_)/P_+.25)%1-.25;return np.clip((y-tri(p*P_,d1,w)-tri((p-ph)*P_,d2,w))/np.hypot(s,.01),-6,6)
o=least_squares(f,[P,T0,.55,.55,.482,.075],x_scale=[1e-5,.002,.05,.05,.001,.01]);cov=np.linalg.inv(o.jac.T@o.jac)*max(1,2*o.cost/len(t));print('ZTF fit: P %.6f+-%.6f T0 %.4f+-%.4f depths %.2f %.2f second at %.4f half length %.1f h, chi2/n %.2f'%(o.x[0],cov[0,0]**.5,o.x[1],cov[1,1]**.5,o.x[2],o.x[3],o.x[4],o.x[5]*24,2*o.cost/len(t)))
q=o.x;pf=lambda T:((T-q[1])/q[0]+.25)%1-.25
for even in(0,1):
    n=np.floor((t-q[1])/q[0]+.25).astype(int)%2==even;p=pf(t);k=n&(np.abs(p)*q[0]<q[5]);print('main,','even' if even==0 else 'odd','cycles: scale of model depth %.2f (n %d)'%(np.sum(y[k]*tri(p[k]*q[0],q[2],q[5]))/np.sum(tri(p[k]*q[0],q[2],q[5])**2),k.sum()))
R=[r for r in csv.DictReader(l for l in open('as.csv') if l[0]!='#') if r['band']=='g' and r['detected']=='1'];T=np.array([float(r['bjd'])-2457000 for r in R]);fl=np.array([float(r['flux']) for r in R]);c=np.array([r['camera'] for r in R]);fl=fl/np.array([np.median(fl[c==a]) for a in c]);p=pf(T);sd=1.4826*np.median(np.abs(fl-1))
for nme,c0 in(('main',0),('second',q[4])):
    k=np.abs(p-c0)*q[0]<q[5]*.55;print('ASAS-SN',nme,'n',k.sum(),'mean flux %.3f +- %.3f'%(np.mean(fl[k]),sd/np.sqrt(max(k.sum(),1))))
k=(np.abs(p)*q[0]>.15)&(np.abs(p-q[4])*q[0]>.15);print('ASAS-SN outside n',k.sum(),'mean %.3f scatter %.3f'%(np.mean(fl[k]),sd));rng=np.random.default_rng(1)
G=[r for r in csv.DictReader(l for l in open('ga.csv') if l[0]!='#') if r['g_mag']];TG=np.array([float(r['bjd_tdb_g'])-2457000 for r in G]);mg=np.array([float(r['g_mag']) for r in G]);pg=pf(TG);d=mg-np.median(mg);i=np.argsort(-d)[:4];print('Gaia visits',len(G),'scatter %.3f'%(1.4826*np.median(np.abs(d))),'faintest: ',[(round(float(d[j]),3),'%.1f h from main'%(pg[j]*q[0]*24),'%.1f h from second'%((pg[j]-q[4])*q[0]*24)) for j in i])
print('--- ASAS-SN points near the main eclipse');k=np.abs(p)*q[0]<q[5]*1.2
for a,b_,cc in sorted(zip(T[k],fl[k],c[k])):print('%.4f %+.2f h flux %.2f cam %s expected %.2f'%(a,pf(np.array([a]))[0]*q[0]*24,b_,cc,1.08*10**(-.4*tri(pf(np.array([a]))[0]*q[0],q[2],q[5]))))
mod=lambda PH0:10**(-.4*(tri((((T-q[1])/q[0]-PH0+.25)%1-.25)*q[0],q[2],q[5])+tri((((T-q[1])/q[0]-PH0-q[4]+.25)%1-.25)*q[0],q[3],q[5])))
def amp(PH0):m=1-mod(PH0);return np.sum((np.median(fl)-fl)*m)/np.sum(m*m)
a0=amp(0);ct=np.array([amp(x) for x in rng.uniform(.03,.97,4000)]);print('ASAS-SN eclipse strength (1=as in ZTF): %.2f, random phases %.2f+-%.2f, share as strong %.3f'%(a0,ct.mean(),ct.std(),(ct>=a0).mean()))
