# Controls with the clean templates. (a) 396486931: star C's speeds shuffled over visits. (b) 32000625: neighbour's scan term shuffled. (c) 32000625: the pair with random inner phases.
import sys; sys.argv=['x','396']
from ext import *
from t3 import S396
from multiprocessing import Pool
A3=S396('396486931'); E3=Ext(A3); q3=np.array([50.2,12.7,67.6,-16.4,148,-14.8]); B3=[(6587,q3[2],q3[3]+A3.vA(q3[0],q3[1])),(5182,7,A3.vD(q3[4],q3[5]))]; b3=E3.chi(B3)
S2=Same('32000625'); E2=Ext(S2); C2=(5854,0,19.2+S2.vC(19.1)); b2=E2.chi([C2]); D2=(4912,0,S2.vD(149,15.7)); bp=E2.chi([C2,D2])
def gainC(o):
    best=0,0,0
    for KC in range(4,61,4):
        for vC in (-20,-16,-12):
            x,l,_=E3.chi(B3+[(4912,0,vC-o*KC)],True)
            if l[2]>0 and b3-x>best[0]: best=(b3-x,KC,l[2])
    return best
def gainD(cs):
    best=0,0,0
    for kap in range(-250,251,25):
        for v in (8,12,16,20,24):
            x,l,_=E2.chi([C2,(4912,0,v+kap*.334*cs)],True)
            if l[1]>0 and b2-x>best[0]: best=(b2-x,kap,v)
    return best
def gainP(sn):
    best=0,0,0; o=S2.c['Kab']*S2.out+19.2
    for K1 in range(70,171,10):
        for K2 in range(70,171,10):
            x,l,_=E2.chi([C2,D2,(4464,50,o-K1*sn),(4464,50,o+K2*sn)],True)
            if (l>0).all() and bp-x>best[0]: best=(bp-x,K1,K2)
    return best
def f(a):
    k,i=a; r=np.random.default_rng(i)
    return gainC(A3.out[r.permutation(len(A3.out))])[0] if k=='C' else gainD(S2.cs[r.permutation(len(S2.cs))])[0] if k=='D' else gainP(np.sin(2*np.pi*r.random(len(S2.sn))))[0]
if __name__=='__main__':
    R={'C':gainC(A3.out),'D':gainD(S2.cs),'P':gainP(S2.sn)}
    for k,n in (('C',200),('D',200),('P',200)):
        with Pool(1) as p: z=np.array(p.map(f,[(k,i) for i in range(n)],chunksize=5))
        np.save(f'ctlext_{k}.npy',z); print(k,'real drop %.1f at'%R[k][0],np.round(R[k][1:],3),'| %d controls: max %.1f, 95%% %.1f, median %.1f, as good: %d'%(n,z.max(),np.quantile(z,.95),np.median(z),(z>=R[k][0]).sum()),flush=True)
