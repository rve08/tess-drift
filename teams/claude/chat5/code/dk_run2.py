import sys,time,pickle;sys.path.insert(0,'/root/work/code')
from dk_fit3 import *
from multiprocessing import Pool
from dk_run3 import best
def go(j):
    st,p=j;t=time.time();b=best(st,p)[0];f=Fit(st,p.split('+'));x,c=f.polish(b[3]);x2,c2=f.level2(x);return st,p,x,c,x2,c2,f.off,f.laps,f.k,f.nact,time.time()-t
if __name__=='__main__':
    res=[]
    with Pool(2) as P:
        for r in P.imap_unordered(go,[('A','b'),('A','b2'),('A','d'),('A','c'),('A','a'),('B','b+e2'),('B','d2'),('B','b+c2'),('B','b+d')]):
            res.append(r);pickle.dump(res,open('/root/work/nob/dk_run2.pkl','wb'));print(r[0],r[1],'frozen %.1f k %d | per lap %.1f k %d'%(r[3],r[8],r[5],r[8]+r[9]),np.round(r[6],2),'%.0fs'%r[10],flush=True)
