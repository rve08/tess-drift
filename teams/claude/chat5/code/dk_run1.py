import sys,time,pickle;sys.path.insert(0,'/root/work/code')
from dk_fit import *
from multiprocessing import Pool
J=[('A',p) for p in(['a'],['b'],['b2'],['c'],['c2'],['d'])]+[('B',p) for p in(['b'],['c2'],['d'],['d2'],['b','c'],['b','c2'],['b','d'],['b','e2'])]
def go(j):
    st,p,sd=j;t=time.time();f=Fit(st,p);x,c=f.fit(seed=sd,gens=350);return st,'+'.join(p),sd,x,c,f.k,time.time()-t
if __name__=='__main__':
    res=[];jobs=[(a,b,s) for s in range(4) for a,b in J]
    with Pool(2) as P:
        for r in P.imap_unordered(go,jobs):
            res.append(r);pickle.dump(res,open('/root/work/nob/dk_run1.pkl','wb'));print(r[0],r[1],r[2],'chi2 %.1f k %d  %.0fs'%(r[4],r[5],r[6]),flush=True)
