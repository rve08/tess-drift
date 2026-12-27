import m170 as d,numpy as np,pickle,time
from lap import day
from tri import *
d.SGN=1;R=pickle.load(open('m170.pkl','rb'));d.HI['rj']=9.;old=d.resid
F=[]
import inspect
src=inspect.getsource(d.resid).replace('np.clip(rv,-6,6)','np.clip(rv,-3.5,3.5)');exec(src,d.__dict__)
for r in (R[0],R[2]):
    x=dict(zip(d.NM,r[2]),mB=.55,mC=.5,rj=7.);f=d.fit(x,max_nfev=60);F.append(f);print(round(f.cost,1),flush=True)
f=min(F,key=lambda f:f.cost);J=f.jac;C=np.linalg.pinv(J.T@J,rcond=1e-18);sd=np.sqrt(np.diag(C))
for n,a,e in zip(d.NM,f.x,sd): print('%s %.5f +- %.5f'%(n,a,e))
keep,(va,g),ph,a2,fc=d.resid(f.x,full=True);print('light centre',ph,'a2',a2,'fc',fc)
for s in sorted(d.S):
    q=[y-m for S,t,y,m,K in keep if S==s and K==1];q=np.concatenate(q);print(s,'rms %.4f'%q.std())
q=[y-m for S,t,y,m,K in keep if K==2][0];print('third-star window rms %.4f'%q.std())
rng=np.random.default_rng(1);L=np.linalg.cholesky(C+np.diag(np.diag(C))*1e-9);X=f.x+(L@rng.normal(size=(len(f.x),400))).T;lo=np.array([d.LO[n] for n in d.NM]);hi=np.array([d.HI[n] for n in d.NM]);X=np.clip(X,lo+1e-9,hi-1e-9)
i=d.NM.index
def ev(x,t0,h=2.5):
    p,q=d.pars(x);t=np.arange(t0-h,t0+h,.004);y=light(t,p);p0=dict(p);p0['RC']=1e-6;z=light(t,p0)-y;k=np.where(z>.002)[0];return [] if not len(k) else [(t[j[np.argmax(z[j])]],z[j].max(),t[j[0]],t[j[-1]]) for j in np.split(k,np.where(np.diff(k)>1)[0]+1)]
print('S15 event',ev(f.x,1712))
for n in(1,2,3,4,5):
    T=X[:,i('Tc')]+n*X[:,i('P2')];m=f.x[i('Tc')]+n*f.x[i('P2')];E=[ev(x,x[i('Tc')]+n*x[i('P2')]) for x in X[:60]];E=[e for e in E if e];big=np.array([max(e,key=lambda q:q[1])[0] for e in E]);print(n,'line-up %.2f +- %.2f'%(m,T.std()),day(m),'deepest at %.2f +- %.2f'%(np.median(big),big.std()),'depth %.3f..%.3f'%(min(max(q[1] for q in e) for e in E),max(max(q[1] for q in e) for e in E)),'best',[(round(a,2),round(b,3)) for a,b,_,_ in ev(f.x,m)])
pickle.dump(dict(x=f.x,C=C,NM=d.NM,keep=keep,rv=(d.RV,va,g),T1=d.T1),open('m170c.pkl','wb'))
