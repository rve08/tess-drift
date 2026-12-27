# invented stars through the same search (RULE_next_laps.md 7)
import sys,os,pickle,time;sys.path.insert(0,'code')
import nob_n as n,nob_o as o,numpy as np
from multiprocessing import get_context
def one(a):
    t,i=a;f=f'nob/nsf/{t}_{i}.pkl'
    if os.path.exists(f):return pickle.load(open(f,'rb'))
    s=n.NS(t);rng=np.random.default_rng(100*i+7);P=float(np.exp(rng.uniform(np.log(100),np.log(6000))));qa=rng.uniform(.35,.65);K=499.005*(rng.uniform(3,9)*(P/365.25)**2)**(1/3)*np.sqrt(1-rng.uniform(0,.75)**2);p=(P,rng.uniform(0,.8),rng.uniform(),rng.uniform(0,2*np.pi),K,qa);S=s.S
    s.y=np.ascontiguousarray(o.curveg(p,s.x,s.k,*S['P'])+rng.normal(size=len(s.x))/s.w);L=[]
    for b,T,y,e in s.LC:
        z=np.zeros(len(T))
        for k in(0,1):
            if k not in s.inf:continue
            d=[np.nanmedian(S['E'][k,j][:,2]) for j in range(len(S['sh'][k]))];dl=o.curveg(p,T-s.Tm,np.full(len(T),k),*S['P'])/86400
            for j,(ph,w,q) in enumerate(S['sh'][k]):
                if j and not np.isfinite(d[j]):continue
                of=0. if j==0 else (s.sl[k][0]+s.sl[k][1]*(T-s.Tm))/86400;z-=s.f[k].get(b,1.)*d[j]*o.shape(o.fo(T,S['T'][k]+dl+of+ph*S['P'][k],S['P'][k]),w,q,.001)
        L.append((b,T,z+rng.normal(size=len(T))*e,e))
    s.LC=L;s.build();A=s.full(nt=11,nw=11);u=n.sumup(A);r=dict(t=t,i=i,P=P,e=p[1],best=u['best'],low=u['low'],high=u['high'],riv=len(u['rivals']),steady=sum(s.steady()));os.makedirs('nob/nsf',exist_ok=True);pickle.dump(r,open(f,'wb'));return r
if __name__=='__main__':
    t=int(sys.argv[1])
    with get_context('fork').Pool(2) as p:
        for r in p.imap_unordered(one,[(t,i) for i in range(int(sys.argv[2]))],chunksize=1):print(t,r['i'],'true %.0f e %.2f -> %.0f (%.0f-%.0f) rivals %d gain %.0f'%(r['P'],r['e'],r['best'][1],r['low'],r['high'],r['riv'],r['steady']-r['best'][0]),'FOUND' if r['riv']==0 else '','WRONG' if abs(np.log(r['best'][1]/r['P']))>.05 else '',flush=True)
