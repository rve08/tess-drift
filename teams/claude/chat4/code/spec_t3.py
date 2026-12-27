# TIC 396486931: star A (bright, fast-turning), the neighbour D 0.22 arcsec away, and the third star C.
from t2 import *
class S396(Same): main='A'
if __name__=='__main__':
    S=S396('396486931'); d=S.d; print('noise by frequency',np.round(S.n[::40],2)); print('scan NaN:',d.t[S.nan])
    f=lambda q:S.chi([(1,abs(q[1]),S.vA(q[0]))]); b=min((opt(S,f,[k,60],[5,10]) for k in(40,50,60)),key=lambda z:z[0]); print('A only: chi2 %.1f K1 %.2f vsini %.1f  (data %d)'%(b[0],*b[1],2*len(d.f)*len(d.t)))
    # is the outer motion of the pair in the spectra? scale of K_AB
    f=lambda q:S.chi([(1,abs(q[1]),S.vA(q[0],q[2]))]); g=opt(S,f,[b[1][0],b[1][1],12.3],[5,10,4]); print('A only, outer speed free: chi2 %.1f K1 %.2f vsini %.1f K_AB %.2f'%(g[0],*g[1]))
    print('--- add neighbour D'); A0=b
    for kap in (-250,-200,-145,-100,-50,0,50,100,145,200,250):
        o=min((opt(S,lambda q:S.chi([(1,abs(q[1]),S.vA(q[0])),(abs(q[2]),0,S.vD(kap,q[3]))]),[b[1][0]+3,b[1][1],.1,x],[5,10,.05,10]) for x in(-15,15)),key=lambda z:z[0]); print('  kappa %5d drop %.1f'%(kap,b[0]-o[0]),'K1 %.1f vsini %.1f r_D %.3f v0 %.1f'%tuple(o[1]),flush=True)
