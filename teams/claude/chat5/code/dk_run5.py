# star A, one number per lap: start the disc also from the opaque family (thin dark strip that covers part of the star)
import sys,time,pickle;sys.path.insert(0,'/root/work/code')
from dk_fit3 import *
from multiprocessing import Pool
R4=[r for r in pickle.load(open('/root/work/nob/dk_run4.pkl','rb')) if r[0]=='A']
def go(j):
    p,sd,ext=j;r=np.random.default_rng(sd);f=Fit('A',[p],ext=ext);x=min([q for q in R4 if q[1]==p],key=lambda q:q[4])[3].copy();n=f.names
    x[n.index('ln_t')]=r.uniform(1.,2.5);x[n.index('ln_q')]=np.log(r.uniform(.03,.09));x[n.index('ln_R')]=np.log(r.uniform(45,58));x[n.index('ln_s')]=np.log(r.uniform(.5,4));x[n.index('th')]=r.uniform(-.1,.2);x[n.index('cosi')]=r.choice([-1,1])*r.uniform(.002,.012)
    if p=='b2':x[n.index('hole')]=r.uniform(.03,.6)
    x,c=f.polish(x,n=2);x2,c2=f.level2(x,rounds=6);return p,sd,ext,x,c,x2,c2,f.off,f.k,f.nact
if __name__=='__main__':
    res=[]
    with Pool(2) as P:
        for r in P.imap_unordered(go,[(p,s,e) for e in(0.,.045) for s in range(8) for p in('b','b2')]):
            res.append(r);pickle.dump(res,open('/root/work/nob/dk_run5.pkl','wb'));print(r[0],r[1],r[2],'frozen %.1f per lap %.1f k %d+%d'%(r[4],r[6],r[8],r[9]),np.round(r[7],1),{n:round(float(v),2) for n,v in zip(Fit('A',[r[0]]).names,r[5])} if r[1]<20 else '',flush=True)
