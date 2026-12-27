# second version of the measure (errors in the fades enlarged), leave-one-lap-out, and 20 fakes per model
import sys,time,pickle;sys.path.insert(0,'/root/work/code')
from dk_fit3 import *
from multiprocessing import Pool
def best(st,p):
    R=[r for f in('dk_run1.pkl','dk_run1b.pkl','dk_run4.pkl') for r in pickle.load(open('/root/work/nob/'+f,'rb')) if r[0]==st and r[1]==p and (f=='dk_run4.pkl' or p in('a','c','c2','d','d2','b+c','b+d'))];return sorted(R,key=lambda r:r[4])
M=dict(A=['b','b2','d','c','a'],B=['b+e2','d2','b+c2','b+c'])
def go(j):
    k=j[0];t=time.time()
    if k=='ext':
        _,st,p,ext=j;o=(1e9,)
        for r in best(st,p)[:2]:
            f=Fit(st,p.split('+'),ext=ext);x,c=f.polish(r[3])
            if c<o[0]:o=(c,x)
        return j,o[0],o[1],f.k
    if k=='loo':
        _,st,p,ext,l,x0=j;f=Fit(st,p.split('+'),ext=ext);oth=[i for i in f.laps if i!=l];g=Fit(st,p.split('+'),ext=ext,laps=oth);x,c=g.polish(x0,n=1);h=Fit(st,p.split('+'),ext=ext,laps=[l]);k_=h.use&h.infade();return j[:5],h.chi(x,parts=True)[0],int(k_.sum())
    if k=='fake':
        _,st,truth,i,ext,X=j;f0=Fit(st,truth.split('+'),ext=ext);F=f0.light(X[truth]);co=f0.coef(X[truth]);r=np.random.default_rng(1000*i+7);d=f0.d.copy();d['dm']=-2.5*np.log10(np.maximum(F,1e-3))+f0.sig*r.normal(size=len(F));out={}
        for p in X:
            f=Fit(st,p.split('+'),data=d,ext=ext);x,c=f.polish(X[p],n=1);out[p]=(c,f.k)
        return j[:4],out
if __name__=='__main__':
    st=sys.argv[1];res=dict(ext=[],loo=[],fake=[]);fn=f'/root/work/nob/dk_run3g_{st}.pkl'
    b0=min(M[st],key=lambda p:best(st,p)[0][4]);f=Fit(st,b0.split('+'));x=best(st,b0)[0][3];cf=f.coef(x);r_=(f.m+2.5*np.log10(f.light(x)))*f.W-f.Dm@cf;I=f.infade();r0=r_/f.W
    ext=0.
    for _ in range(60):
        z=(r0[I]**2/(f.sig[I]**2+ext**2)).sum()/I.sum()
        ext=np.sqrt(max(0,ext**2+.0005*(z-1)))
    print(st,'best',b0,'extra noise in the fades',round(ext,4),'mag, chi2 in fades before',round((r_[I]**2).sum(),1),'for',I.sum(),flush=True);res['extval']=ext
    with Pool(2) as P:
        for r in P.imap_unordered(go,[('ext',st,p,ext) for p in M[st]]):res['ext'].append(r);print(r[0][2],'chi2 %.1f k %d'%(r[1],r[3]),flush=True)
        X={r[0][2]:r[2] for r in res['ext']};pickle.dump(res,open(fn,'wb'))
        mm=M[st][:4] if st=='A' else M[st][:3];laps=[l for l in f.laps if (I&(f.lap==l)).sum()>=(5 if st=='A' else 20)]
        for r in P.imap_unordered(go,[('loo',st,p,ext,l,X[p]) for l in laps for p in mm]):res['loo'].append(r)
        pickle.dump(res,open(fn,'wb'));T=pd.DataFrame([(r[0][2],r[0][4],r[1]) for r in res['loo']],columns=['m','lap','c']).pivot(index='lap',columns='m',values='c');print(T.round(1).to_string());print(T.sum().round(1).to_string(),flush=True)
        mm=mm[:3]
        for r in P.imap_unordered(go,[('fake',st,t,i,ext,{p:X[p] for p in mm}) for i in range(20) for t in mm]):
            res['fake'].append(r);pickle.dump(res,open(fn,'wb'))
        N=len(f.t);C_=pd.DataFrame(0,index=mm,columns=mm)
        for j,o in res['fake']:C_.loc[j[2],min(o,key=lambda p:o[p][0]+o[p][1]*np.log(N))]+=1
        print('rows: truth, columns: winner');print(C_.to_string(),flush=True)
