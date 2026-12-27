import dmsge as d,numpy as np,pickle,time,json
from lap import day
from tri import *
d.SGN=1;R=pickle.load(open('dm1.pkl','rb'));b=min(R,key=lambda r:r[1]);old=['mA','mB','mC','RA','RB','RC','lB','lC','u','P1','T1','i1','P2','ec','es','Tc','i2','dO','d54','d80','d81','g','rj'];F=[]
for ec,P in((-.014,133.43),(.0,133.68),(.01,133.8)): F.append(d.fit(dict(dict(zip(old,b[2])),d14=0.,ec=ec,P2=P),max_nfev=40));print('start',P,'cost',F[-1].cost,'P2',F[-1].x[d.NM.index('P2')],flush=True)
f=min(F,key=lambda f:f.cost);J=f.jac;C=np.linalg.pinv(J.T@J,rcond=1e-18);NM=d.NM
sd=np.sqrt(np.diag(C));print('cost',f.cost);[print('%s %.5f +- %.5f'%(n,a,e)) for n,a,e in zip(NM,f.x,sd)]
keep,(va,vb,g),ph,a2,fc=d.resid(f.x,full=True)
for s in(14,40,54,80,81):
    for k in(1,2):
        q=[y-m for S,t,y,m,K in keep if S==s and K==k]
        if q: q=np.concatenate(q);print('S',s,'pair eclipses' if k==1 else 'third-star window','rms %.5f n %d'%(q.std(),len(q)))
print('speeds A',(d.RV[:,1]-va-g).round(1),'B',(d.RV[:,3]-vb-g).round(1),'light centre',ph,'a2',a2,'light share of C',fc)
rng=np.random.default_rng(1);L=np.linalg.cholesky(C+np.diag(np.diag(C))*1e-9);X=f.x+(L@rng.normal(size=(len(f.x),250))).T
lo=np.array([d.LO[n] for n in NM]);hi=np.array([d.HI[n] for n in NM]);X=X[np.all((X>lo)&(X<hi),1)]
X=X[np.argsort(rng.uniform(size=len(X)))][:200];print('kept',len(X))
wt=np.array([-.5*(np.sum(d.resid(x)**2)) for x in X[:60]]);z=np.array([-.5*((x-f.x)@np.linalg.solve(C+np.diag(np.diag(C))*1e-9,x-f.x)) for x in X[:60]]);w=np.exp((wt-z)-(wt-z).max());print('Gauss check: effective share of samples %.2f'%(w.sum()**2/(w**2).sum()/60))
out={}
for n in(-12,-11,-1,0,1,2,3,13,14,15): 
    pass
P2=f.x[NM.index('P2')];ev=[]
def events(x,t0,h=2.2):
    """times and depths of the extra dips near t0: light with all three minus light with the third star's crossings switched off"""
    p,q=d.pars(x);t=np.arange(t0-h,t0+h,.002);y=light(t,p);p0=dict(p);p0['RC']=1e-6;y0=light(t,p0);z=y0-y;o=[]
    k=np.where(z>.002)[0]
    if len(k)==0: return []
    for j in np.split(k,np.where(np.diff(k)>1)[0]+1): o.append((t[j[np.argmax(z[j])]],z[j].max(),t[j[0]],t[j[-1]]))
    return o
tab=[]
for k in range(-8,18):
    for kind in(0,1):
        T0=[]
        for x in X[:60]:
            p,q=d.pars(x);e=p['e2'];
            if kind==0: T0.append(q['Tc']+k*q['P2'])
            else:
                ff=np.pi/2-p['w2'];E=2*np.arctan2(np.sqrt(1-e)*np.sin(ff/2),np.sqrt(1+e)*np.cos(ff/2));tt=p['Tp2']+q['P2']/2/np.pi*(E-e*np.sin(E));tt=q['Tc']+((tt-q['Tc'])%q['P2']);T0.append(tt+k*q['P2'])
        m,s=np.median(T0),np.std(T0);cov=any(d.S[u][1][0]-1<m<d.S[u][1][-1]+1 for u in d.S)
        if cov or m>4380:
            E_=[events(x,T0[i]) for i,x in enumerate(X[:25])];best=events(f.x,np.median(T0))
            tab.append(dict(kind=kind,k=k,T=m,eT=s,best=best,n=[len(z) for z in E_],first=[z[0][2] for z in E_ if z],last=[z[-1][3] for z in E_ if z]));print('kind',kind,'line-up %.3f +- %.3f'%(m,s),day(m),'best model dips',[('%.2f'%a,'%.3f'%b_) for a,b_,_,_ in best],'start %.2f..%.2f end %.2f..%.2f'%(min(tab[-1]['first'],default=0),max(tab[-1]['first'],default=0),min(tab[-1]['last'],default=0),max(tab[-1]['last'],default=0)),flush=True)
pickle.dump(dict(x=f.x,C=C,NM=NM,X=X,keep=keep,tab=tab,rv=(d.RV,va,vb,g)),open('dm3.pkl','wb'))
