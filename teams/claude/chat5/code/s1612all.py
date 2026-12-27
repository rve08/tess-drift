import sys;sys.path.insert(0,'code')
import io,contextlib
from multiprocessing import Pool
from j1612 import *
b0=np.load('out/j1612.npy');W=[b0]+[b0+np.array(v) for v in ((.2,.1,-.1,1,-.3),(.3,-.1,.1,-1,-.5),(-.15,.2,0,2,-.2))]
z=lin(T,d2,np.hypot(e2,60),[np.ones(6),T/1000])[0]*np.hypot(e2,60);line=d2-z
def o(k):
    D2=line+z[list(k)];b=fit(D2,starts=W);r1,r2,z1,z2=tm(b.x,D2,40,60);return 2*b.cost,-z2[2]/z1[2]
if __name__=='__main__':
    c=o(range(6))
    with Pool(2) as q:R=np.array(q.map(o,[k for k in itertools.permutations(range(6))][1:]))
    g=(R[:,0]<=c[0]+1)&(R[:,1]>1)&(R[:,1]<6);print('real',c,'as good:',g.sum(),'of',len(R),'better',((R[:,0]<=c[0])&(R[:,1]>1)&(R[:,1]<6)).sum())
