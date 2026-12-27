from t3 import *
S=S396('396486931'); d=S.d
def model(q,C=False,extraC=None):
    K1,vs,rD,kap,v0,Kab=q[:6]; m=[(1,abs(vs),S.vA(K1,Kab)),(abs(rD),0,S.vD(kap,v0))]
    if C: m.append((abs(q[6]),0,(extraC if extraC is not None else -S.out)*q[7]))
    return m
x0=[50,66,.22,125,0,12.3]; st=[4,8,.06,25,4,3]
if __name__=='__main__':
    f=lambda q:S.chi(model(q)); b=None
    for K in (45,50,56):
        g=opt(S,f,[K]+x0[1:],st); g=opt(S,f,g[1],[s/2 for s in st]); b=g if b is None or g[0]<b[0] else b
    print('A + D: chi2 %.1f | K1 %.2f vsini %.1f r_D %.3f kappa %.0f v0 %.1f K_AB %.2f'%(b[0],*b[1]),flush=True)
    print('--- third star C: speed amplitude opposite to the pair (negative = moving WITH the pair)')
    for KC in range(-60,81,10):
        g=min(((S.chi(model(np.r_[b[1],r,KC],True)),r) for r in(.01,.02,.03,.05,.07,.1,.15,.2))); print('  K_C %4d  drop %.1f  r %.2f'%(KC,b[0]-g[0],g[1]))
    best=None
    for KC in (-30,10,25,40,60):
        g=opt(S,lambda q:S.chi(model(q,True)),np.r_[b[1],.05,KC],st+[.02,8]); g=opt(S,lambda q:S.chi(model(q,True)),g[1],[s/2 for s in st]+[.02,6]); print('  start %d: chi2 %.1f drop %.1f'%(KC,g[0],b[0]-g[0]),np.round(g[1],3),flush=True); best=g if best is None or g[0]<best[0] else best
    np.save('best396.npy',best[1])

