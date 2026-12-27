# Bright star: its own free spectrum. Faint stars: clean comparison spectra of known single stars (fixed), with free light fraction and ABSOLUTE speed.
from t2 import *
from tmpl import templates
TT=templates()
class Hyb:
    def __init__(h,S): h.S=S; h.d=S.d; h.w=S.d.w[:,None]*S.W; h.d_=S.d
    def chi(h,main,faint,full=False):
        """main: (r=1, vsini, vel) of the free star; faint: list of (light, Teff, vsini, abs. velocity)"""
        d=h.d; Y=d.F.copy()
        for l,T,vs,v in faint: Y=Y-l*TT[T][1]*(rot(d.f,vs) if vs>0 else 1.)*np.exp(-2j*np.pi*v[:,None]*d.f/V)
        B=np.exp(-2j*np.pi*main[:,None]*d.f/V); num=(h.w*np.conj(B)*Y).sum(0); den=h.w.sum(0); x=(h.w*np.abs(Y)**2).sum()-(np.abs(num)**2/den).sum(); return (x,num/den) if full else x
if __name__=='__main__':
    from t3 import S396
    S=S396('396486931'); h=Hyb(S)
    f0=lambda q:h.chi(S.vA(q[0],q[1]),[]); b0=opt(S,f0,[40,10],[4,3]); print('A only: %.1f'%b0[0],np.round(b0[1],2))
    R=[]
    for T in (6253,5854,5787,5526,5484,5182,4912):
        f=lambda q:h.chi(S.vA(q[0],q[1]),[(q[2],T,abs(q[5]),S.vD(q[3],q[4]))]); g=opt(S,f,[48,11,.12,130,-28,8],[4,3,.05,25,6,5]); g=opt(S,f,g[1],[2,1.5,.03,12,3,5]); R.append((g[0],T,g[1])); print('A + D(%d): %.1f'%(T,g[0]),'K1 %.2f K_AB %.2f | light %.3f kappa %.0f v_D %.1f vsini %.1f'%tuple(g[1]),flush=True)
    TD,qD,cD=min(R,key=lambda r:r[0])[1],min(R,key=lambda r:r[0])[2],min(R,key=lambda r:r[0])[0]; R=[]
    for T in (5854,5526,5484,5182,4912,4654,4464,4332,3996):
        f=lambda q:h.chi(S.vA(q[0],q[1]),[(q[2],TD,abs(q[5]),S.vD(q[3],q[4])),(q[6],T,0,q[8]-S.out*q[7])]); g=opt(S,f,np.r_[qD,.05,32,-28],[2,1.5,.03,12,3,3,.03,8,6]); g=opt(S,f,g[1],[1,1,.02,8,2,2,.02,4,3]); R.append((g[0],T,g[1])); print('A + D + C(%d): %.1f drop %.1f'%(T,g[0],cD-g[0]),'K1 %.2f K_AB %.2f | light %.3f kappa %.0f v_D %.1f vsini %.1f | C: light %.3f K_C %.1f v_C %.1f'%tuple(g[1]),flush=True)
