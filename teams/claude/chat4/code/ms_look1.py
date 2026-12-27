# step 1: one star only. Either star A (moves with the inner orbit) or the third star C (moves against the pair).
import sys
from gen import *; from tmpl import templates
from scipy.optimize import minimize
import warnings; warnings.filterwarnings('ignore'); import tmpl
TT=templates()
class Fit:
    def __init__(e,S): e.S=S; e.d=S.d; e.set()
    def set(e,mask=None): d=e.d; w=d.w if mask is None else np.where(mask,d.w,0); e.w=w[:,None]*e.S.W; e.y2=(e.w*np.abs(d.F)**2).sum()
    def chi(e,stars,full=False):
        d=e.d; B=[TT[T][1]*(rot(d.f,abs(vs)) if abs(vs)>1 else 1.)*np.exp(-2j*np.pi*v[:,None]*d.f/V) for T,vs,v in stars]
        M=np.array([[np.real((e.w*np.conj(a)*b).sum()) for b in B] for a in B]); b=np.array([np.real((e.w*np.conj(a)*d.F).sum()) for a in B]); l=np.linalg.solve(M,b); x=e.y2-l@b; return (x,l,np.sqrt(np.diag(np.linalg.inv(M)))) if full else x
def opt(f,x0,step,it=700):
    r=minimize(f,x0,method='Nelder-Mead',options=dict(maxiter=it,xatol=1e-2,fatol=1e-2,initial_simplex=np.vstack([x0]+[np.array(x0,float)+np.eye(len(x0))[i]*step[i] for i in range(len(x0))]))); return r.fun,r.x
if __name__=='__main__':
    for tic in sys.argv[1:]:
        S=Gen(tic); E=Fit(S); print('===',tic,'data',2*len(S.d.f)*len(S.d.t),'flat %.0f'%E.y2,flush=True); R=[]
        for T in TT:
            best=min((E.chi([(T,vs,v0-K*S.sn+S.Kab*S.out)]),K,vs,v0) for K in (0,20,50,80,110,140) for vs in (5,40,90) for v0 in range(-80,81,16))
            g=opt(lambda q:E.chi([(T,q[1],q[2]-q[0]*S.sn+S.Kab*S.out)]),best[1:],[8,8,5]); R.append((g[0],'A',T,g[1]))
            if DEP[tic,'p']>.94:
                best=min((E.chi([(T,vs,v0-K*S.out)]),K,vs,v0) for K in (0,8,16,24,32) for vs in (5,40,90) for v0 in range(-80,81,8)); g=opt(lambda q:E.chi([(T,q[1],q[2]-q[0]*S.out)]),best[1:],[5,8,5]); R.append((g[0],'C',T,g[1]))
        R.sort(key=lambda r:r[0]); print('\n'.join('%s %d chi2 %.0f K %.1f vsini %.1f v0 %.1f'%(r[1],r[2],r[0],*r[3]) for r in R[:6]),flush=True)
