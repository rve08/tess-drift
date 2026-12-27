# Per-visit speeds of the bright star with a CLEAN outside template (not made from the noisy data), alone and with the neighbour included.
from hyb import *
from scipy.optimize import minimize_scalar
def visits(S,T,vs,l,faint,lo,hi):
    """faint: list of (light,Teff,vsini,vel). light l of the bright star fitted per visit."""
    d=S.d; w=d.w[:,None]*S.W; Y=d.F.copy(); o=[]
    for lf,Tf,vf,v in faint: Y=Y-lf*TT[Tf][1]*(rot(d.f,vf) if vf>0 else 1.)*np.exp(-2j*np.pi*v[:,None]*d.f/V)
    G=TT[T][1]*(rot(d.f,vs) if vs>0 else 1.)
    for j in range(len(d.t)):
        def f(x):
            M=G*np.exp(-2j*np.pi*x*d.f/V); a=(w[j]*np.real(np.conj(M)*Y[j])).sum()/(w[j]*np.abs(M)**2).sum(); return (w[j]*np.abs(Y[j]-a*M)**2).sum()
        g=np.arange(lo,hi,4.); c=np.array([f(x) for x in g]); m=minimize_scalar(f,bounds=(g[c.argmin()]-6,g[c.argmin()]+6),method='bounded',options=dict(xatol=1e-3)); hh=1.5; cur=(f(m.x+hh)+f(m.x-hh)-2*m.fun)/hh**2; o.append((m.x,np.sqrt(2/cur) if cur>0 else np.nan,m.fun))
    return np.array(o)
if __name__=='__main__':
    S=Same('32000625'); d=S.d
    for T in (4912,5182,5526,5787,5854,6253):
        a=visits(S,T,0,1,[],-60,80); print('template %d: total chi2 %.1f, median offset to Gaia %.2f, rms difference %.2f, median error %.2f'%(T,a[:,2].sum(),np.median(a[:,0]-d.v),np.std(a[:,0]-d.v),np.median(a[:,1])))
    T=5526; a=visits(S,T,0,1,[],-60,80); b=visits(S,T,0,1,[(.107,5182,0,S.vD(150,17.2))],-60,80)
    for j in range(len(d.t)): print('%9.2f Gaia %6.2f+-%.2f mine %6.2f+-%.2f with D %6.2f+-%.2f out %.2f cs %.2f'%(d.t[j],d.v[j],d.ev[j],a[j,0],a[j,1],b[j,0],b[j,1],S.out[j],S.cs[j]))
