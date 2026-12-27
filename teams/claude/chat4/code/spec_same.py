# Sharper test: assume all stars share one spectrum S(s) (free at every frequency), each with its own light fraction, rotation and speed.
# F_j(s) = S(s) * sum_k r_k G(s;vsini_k) exp(-2 pi i s v_jk/V), r of the main star = 1. Only a handful of numbers are added per star, so chance gains are tiny.
import sys; sys.path.insert(0,'/home/claude/work/sp')
from t1 import *
from scipy.special import j1
from scipy.optimize import minimize
def rot(f,vs,eps=.6):
    x=np.maximum(2*np.pi*f*abs(vs)/V,1e-6); a=2*j1(x)/x; b=3*(np.sin(x)-x*np.cos(x))/x**3; k1=(1-eps); k2=2*eps/3; return (k1*a+k2*b)/(k1+k2)
class Same(Star):
    def __init__(s,tic,keep=None):
        super().__init__(tic,keep); s.W=np.ones(len(s.d.f))          # noise weight per frequency, estimated below
        s.whiten()
    def whiten(s):
        d=s.d; v=s.vC(s.c['KC']) if s.c['KC'] and s.main=='C' else s.vA(39.5)
        A=np.exp(-2j*np.pi*v[:,None]*d.f/V); w=d.w[:,None]; S=(w*np.conj(A)*d.F).sum(0)/(w.sum()); R=d.F-S*A; n=(w*np.abs(R)**2).sum(0)/(2*(len(d.t)-1)) # =1 for pure white noise as quoted
        k=np.ones(31)/31; m=np.convolve(np.pad(n,15,mode='edge'),k,'valid'); s.n=m; s.W=1/m
    main='C'
    def chi(s,comp,full=False):
        """comp: list of (r, vsini, velocity array)"""
        d=s.d; B=0
        for r,vs,v in comp: B=B+r*(rot(d.f,vs) if vs>0 else 1.)*np.exp(-2j*np.pi*v[:,None]*d.f/V)
        w=d.w[:,None]*s.W; num=(w*np.conj(B)*d.F).sum(0); den=(w*np.abs(B)**2).sum(0)+1e-9*w.sum(0)
        x=(w*np.abs(d.F)**2).sum()-(np.abs(num)**2/den).sum(); return (x,num/den) if full else x
if __name__=='__main__':
    S=Same('32000625'); d=S.d; print('noise correction by frequency',np.round(S.n[::40],2)); base=S.chi([(1,0,S.vC(18.8))]); print('one star, K_C=18.8: chi2 %.1f for %d data'%(base,2*len(d.f)*len(d.t)))
    # neighbour
    print('--- neighbour: kappa, best light ratio and offset, chi2 drop')
    for kap in (-250,-200,-145,-100,-50,0,50,100,145,200,250):
        best=min((S.chi([(1,0,S.vC(18.8)),(r,0,S.vD(kap,v0))]),r,v0) for r in(.03,.06,.1,.15,.2,.3) for v0 in range(-40,41,8)); print('  %5d  drop %.1f  r %.2f v0 %d'%(kap,base-best[0],best[1],best[2]))
    print('--- pair: grid in K1, K2')
    G=[]
    for K1 in range(40,221,15):
        for K2 in range(40,221,15):
            for vs in (30,60):
                for r in (.1,.2,.35): G.append((S.chi([(1,0,S.vC(18.8)),(r,vs,S.vA(K1)),(r,vs,S.vB(K2))]),K1,K2,vs,r))
    G.sort(); print([(round(base-g[0],1),)+g[1:] for g in G[:8]])
