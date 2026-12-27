# claude4's own orbit model. Linear parameters (clock offset, clock rate, secondary offset, A, gamma, K) are solved or drawn exactly.
import numpy as np
from check_load import *
t,y,e_t,s,sec,ffi=timing(); tv,v,e_v,_=rv()
T0=2600.; C=299792.458
def kepler(M,e):
    M=(M+np.pi)%(2*np.pi)-np.pi
    E=M+e*np.sin(M)/(1-np.sin(M+e)+np.sin(M))
    E=np.where(np.isfinite(E),E,M)
    for _ in range(30):
        f=E-e*np.sin(E)-M; d=1-e*np.cos(E); E=E-f/d/(1-0.5*f*e*np.sin(E)/d**2)
    return E
def basis_t(P,e,Tp,w,tt=t):
    P,e,Tp,w=[np.atleast_1d(q)[:,None] for q in (P,e,Tp,w)]
    E=kepler(2*np.pi*(tt[None]-Tp)/P,e)
    return (np.cos(E)-e)*np.sin(w)+np.sqrt(1-e*e)*np.sin(E)*np.cos(w)
def basis_v(P,e,Tp,w,tt=tv):
    P,e,Tp,w=[np.atleast_1d(q)[:,None] for q in (P,e,Tp,w)]
    E=kepler(2*np.pi*(tt[None]-Tp)/P,e); c=1-e*np.cos(E)
    cn=(np.cos(E)-e)/c; sn=np.sqrt(1-e*e)*np.sin(E)/c
    return -(cn*np.cos(w)-sn*np.sin(w)+e*np.cos(w))       # star C moves opposite to the pair
def lin(D,Y,W):
    """D: (n, m, k), Y (m,) or (n,m), W (n,m) weights=1/var. Returns coefficients, chi2, logdet, covariance"""
    N=np.einsum('nmi,nm,nmj->nij',D,W,D); b=np.einsum('nmi,nm,nm->ni',D,W,np.broadcast_to(Y,W.shape))
    c=np.linalg.solve(N,b[...,None])[...,0]; r=Y-np.einsum('nmi,ni->nm',D,c)
    return c,(W*r*r).sum(1),np.linalg.slogdet(N)[1],N,r
def design_t(P,e,Tp,w,mask=None,extra=None):
    L=basis_t(P,e,Tp,w); n=len(L); o=np.ones_like(L)
    cols=[o,np.broadcast_to((t-T0)/1000,L.shape),np.broadcast_to(s*1.,L.shape),L]
    if extra=='ffi':cols.append(np.broadcast_to(ffi*1.,L.shape))
    D=np.stack(cols,-1)
    return D if mask is None else D[:,mask]
def design_v(P,e,Tp,w,mask=None):
    F=basis_v(P,e,Tp,w); D=np.stack([np.ones_like(F),F],-1)
    return D if mask is None else D[:,mask]
def derived(P,e,w,A,K):
    """K_AB, half swing of the delay, mass function, M_C sin3 i, M_AB sin3 i (solar masses)."""
    Kab=2*np.pi*C*A/(P*86400*np.sqrt(1-e*e))
    G=1.32712440018e11                                    # GM_sun in km3/s2
    fac=P*86400*(1-e*e)**1.5/(2*np.pi*G)
    Mc=fac*(K+Kab)**2*Kab; Mab=fac*(K+Kab)**2*K; f=fac*Kab**3
    return Kab,A*np.sqrt(1-(e*np.cos(w))**2),f,Mc,Mab
