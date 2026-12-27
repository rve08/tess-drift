import sys,time,pickle;sys.path.insert(0,'/root/work/code')
from dk_fit3 import *
from multiprocessing import Pool
def go(j):
    st,p,sd=j;t=time.time();f=Fit(st,p.split('+'));x,c=f.fit(seed=sd+50,gens=500 if st=='A' else 450);return st,p,sd,x,c,f.k,time.time()-t
if __name__=='__main__':
    res=[]
    with Pool(2) as P:
        for r in P.imap_unordered(go,[('A',p,s) for s in range(5) for p in('b','b2')]+[('B','b+e2',s) for s in range(3)]+[('B','b+c2',s) for s in range(2)]):
            res.append(r);pickle.dump(res,open('/root/work/nob/dk_run4.pkl','wb'));print(r[0],r[1],r[2],'chi2 %.1f k %d  %.0fs'%(r[4],r[5],r[6]),flush=True)
