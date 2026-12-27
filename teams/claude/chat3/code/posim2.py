import sys,pickle,copy,numpy as np;from multiprocessing import Pool
from po import *
ALL=list(I)
def wrong(a):
    t,g=a;s0=S(t)
    try:s,b,x=run(t,g,s0.mode);return ('w',t,g,x,s.pgain,s.vgain,s.phys(b.x))
    except Exception as e:return ('w',t,g,None,repr(e)[:80],0,{})
def sim(a):
    t,k=a
    try:
        s=S(t);s.scale();d=pickle.load(open(f'po_{t}.pkl','rb'));p=d['x'];s.res(p,'tvp');rng=np.random.default_rng(k*1000+int(t)%997);z=copy.copy(s)
        ct,cv=s.cols(p);T,V,W=s.T.copy(),s.V.copy(),s.W.copy()
        T[:,1]=ct/s.wt*s.a+rng.normal(0,1/s.wt)
        if len(V):V[:,1]=cv/s.wv*(s.a if s.mode=='A' else s.a3)+rng.normal(0,1/s.wv)
        _,_,_,x,yy=s.orb(W[:,0],p);u=x*np.cos(p[3])-yy*np.sin(p[3]);v=(x*np.sin(p[3])+yy*np.cos(p[3]))*np.cos(p[5]);O=p[4]
        W[:,3]=s.b*((u*np.sin(O)+v*np.cos(O))*s.sn+(u*np.cos(O)-v*np.sin(O))*s.cs)+rng.normal(0,1/s.wp)+W[:,2]*s.plx
        T[:,2]=1/s.wt
        if len(V):V[:,2]=1/s.wv
        W[:,4]=1/s.wp
        z.T,z.V,z.W=T,V,W;z.jt=z.jv=z.jp=0.;z.prep();z.scale();b=z.fit('tvp',np.geomspace(730,36525,60));return ('s',t,k,2*b.cost-sum(z.sep.values()),0,0,z.phys(b.x))
    except Exception as e:return ('s',t,k,None,repr(e)[:80],0,{})
def go(j):return wrong(j[1]) if j[0]=='w' else sim(j[1])
if __name__=='__main__':
    L9=[t for t in L9 if t!='359552377'];J=[('w',(t,g)) for t in L9 for g in ALL if g!=t]+[('s',(t,k)) for k in range(10) for t in L9 if t in('142618244','140736015','336434532','307488184','441804888')]
    R=[]
    with Pool(2) as p:
        for i,r in enumerate(p.imap_unordered(go,J)):
            R.append(r)
            if i%10==9:pickle.dump(R,open('posim2.pkl','wb'));print(i+1,len(J),flush=True)
    pickle.dump(R,open('posim2.pkl','wb'));print('DONE')
