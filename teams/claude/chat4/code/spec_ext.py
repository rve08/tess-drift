# Every star from a clean outside template: F_j = sum_k light_k * template_k(rotation_k, absolute speed_jk). Light fractions solved linearly.
from hyb import *
class Ext:
    def __init__(e,S): e.S=S; e.d=S.d; e.w=S.d.w[:,None]*S.W; e.y2=(e.w*np.abs(S.d.F)**2).sum()
    def chi(e,stars,full=False):
        """stars: list of (Teff, vsini, abs. velocity per visit); returns chi2 with best light fractions"""
        d=e.d; B=[TT[T][1]*(rot(d.f,abs(vs)) if abs(vs)>1 else 1.)*np.exp(-2j*np.pi*v[:,None]*d.f/V) for T,vs,v in stars]
        M=np.array([[np.real((e.w*np.conj(a)*b).sum()) for b in B] for a in B]); b=np.array([np.real((e.w*np.conj(a)*d.F).sum()) for a in B]); l=np.linalg.solve(M,b); x=e.y2-l@b; return (x,l,np.sqrt(np.diag(np.linalg.inv(M)))) if full else x
if __name__=='__main__':
    from t3 import S396
    S=S396('396486931'); E=Ext(S); print('=== TIC 396486931, data',2*len(S.d.f)*len(S.d.t))
    for TA in (6587,6253,5854):
        f=lambda q:E.chi([(TA,q[2],q[3]+S.vA(q[0],q[1]))]); g=opt(S,f,[40,11,66,-28],[4,3,8,5]); print('A(%d) alone: %.1f'%(TA,g[0]),np.round(g[1],2)); a0=g[0]
        f=lambda q:E.chi([(TA,q[2],q[3]+S.vA(q[0],q[1])),(5182,7,S.vD(q[4],q[5]))]); g=opt(S,f,[49,11,66,-15,140,-15],[4,3,8,5,20,5]); g=opt(S,f,g[1],[2,1.5,4,3,10,3]); print('  + D: %.1f drop %.1f'%(g[0],a0-g[0]),np.round(g[1],2)); d0=g
        for TC in (5182,4912,4464):
            f=lambda q:E.chi([(TA,q[2],q[3]+S.vA(q[0],q[1])),(5182,7,S.vD(q[4],q[5])),(TC,0,q[7]-S.out*q[6])]); k=opt(S,f,np.r_[d0[1],28,-15],[2,1.5,4,3,10,3,8,5]); k=opt(S,f,k[1],[1,1,2,2,6,2,4,3]); q=k[1]; x,l,s=E.chi([(TA,q[2],q[3]+S.vA(q[0],q[1])),(5182,7,S.vD(q[4],q[5])),(TC,0,q[7]-S.out*q[6])],True); print('  + C(%d): %.1f drop %.1f | K1 %.2f K_AB %.2f vsini %.1f v_A %.2f | kappa %.0f v_D %.2f | K_C %.2f v_C %.2f | light'%(TC,x,d0[0]-x,*q),np.round(l,3),'+-',np.round(s,3),flush=True)
