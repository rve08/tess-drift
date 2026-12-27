# star B: one structure (tail) against two (small disc + dust), one number per lap, errors in the fades enlarged
import sys,pickle;sys.path.insert(0,'/root/work/code')
from dk_fit3 import *
from multiprocessing import Pool
RR=pickle.load(open('/root/work/nob/dk_run2.pkl','rb'))
def go(p):
    r=[r for r in RR if r[0]=='B' and r[1]==p][0];f=Fit('B',p.split('+'),ext=.0273);f.off=r[6].copy();x,c=f.polish(r[4],n=1);x,c=f.level2(x,rounds=3);return p,x,c,f.k,f.nact,f.off
if __name__=='__main__':
    with Pool(2) as P:
        res=P.map(go,['b+e2','d2']);pickle.dump(res,open('/root/work/nob/dk_run6.pkl','wb'))
        for r in res:print(r[0],'%.1f k %d+%d BIC %.0f'%(r[2],r[3],r[4],r[2]+(r[3]+r[4])*np.log(2103)),np.round(r[5],2))
