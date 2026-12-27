# claude4: split Gaia's single-visit spectra into one spectrum per star (Fourier method, no star models).
# F_j(s) = sum_k S_k(s) exp(-2 pi i s v_jk / V). For given speeds v_jk the star spectra S_k follow from linear least squares at every frequency s.
import numpy as np,csv,sys,json
from scipy.interpolate import CubicSpline
C=299792.458; N=1024; L0,L1=np.log(846.3),np.log(869.6); X=np.linspace(L0,L1,N,endpoint=False); V=(L1-L0)*C; DV=V/N; WL=np.exp(X)
U='/mnt/user-data/uploads/tess-drift/'
def load(tic,edge=40):
    z=np.load(f'/home/claude/work/sp/spec_{tic}.npz'); W,F,E,M=z['W'],z['F'],z['E'],z['M']; G=[];S=[]
    tap=np.ones(N); r=.5-.5*np.cos(np.pi*(np.arange(edge)+.5)/edge); tap[:edge]=r; tap[-edge:]=r[::-1]
    for f,e in zip(F,E):
        ok=np.isfinite(f)&np.isfinite(e)&(e>0); g=np.interp(W,W[ok],f[ok]); er=np.interp(W,W[ok],e[ok])
        c=np.polyfit(X-X.mean(),CubicSpline(W,g)(WL),3); # gentle continuum, robust: clip absorption
        y=CubicSpline(W,g)(WL); b=np.ones(N,bool)
        for _ in range(8): c=np.polyfit((X[b]-X.mean())*1e2,y[b],3); q=np.polyval(c,(X-X.mean())*1e2); r_=y-q; s=np.std(r_[b]); b=(r_>-1.*s)&(r_<3*s)
        G.append((y/q-1)*tap); S.append(np.sqrt(np.mean(np.interp(WL,W,er)**2*tap**2)))
    return np.array(G),np.array(S),M
SMIN,SMAX=5,380
class Data:
    def __init__(s,tic,keep=None):
        G,S,M=load(tic); keep=np.ones(len(G),bool) if keep is None else keep
        s.G=G[keep]; s.sig=S[keep]; s.t=M[keep,0]; s.v=M[keep,1]; s.ev=M[keep,2]; s.vb=M[keep,3]; s.F=np.fft.rfft(s.G,axis=1)[:,SMIN:SMAX]; s.f=np.arange(SMIN,SMAX); s.w=2/(N*s.sig**2); s.y2=(s.w[:,None]*np.abs(s.F)**2).sum()
    def chi(s,vel,ridge=1e-3,full=False,scale=None):
        """vel: (K, J) speeds of the K stars at the J visits [km/s]"""
        A=np.exp(-2j*np.pi*vel[:,:,None]*s.f/V)                 # K,J,S
        if scale is not None: A=A*scale[:,:,None]
        Ac=np.conj(A)*s.w[None,:,None]
        M=np.einsum('kjs,ljs->skl',Ac,A,optimize=True); b=np.einsum('kjs,js->sk',Ac,s.F,optimize=True); K=len(vel)
        M=M+np.eye(K)*ridge*s.w.sum(); c=np.linalg.solve(M,b[...,None])[...,0]
        x=s.y2-np.real(np.einsum('sk,sk->',np.conj(c),b))
        return (x,c) if full else x
    def spectra(s,c):
        Z=np.zeros((c.shape[1],N//2+1),complex); Z[:,SMIN:SMAX]=c.T; return np.fft.irfft(Z,N,axis=1)
def kep(M,e):
    M=(M+np.pi)%(2*np.pi)-np.pi; E=M+e*np.sin(M)
    for _ in range(25): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def outer(t,P,e,Tp,w):
    """shape of the pair's outer velocity (multiply by K_AB) and of the delay (multiply by A seconds)"""
    E=kep(2*np.pi*(t-Tp)/P,e); d=1-e*np.cos(E); cn=(np.cos(E)-e)/d; sn=np.sqrt(1-e*e)*np.sin(E)/d
    return cn*np.cos(w)-sn*np.sin(w)+e*np.cos(w),(np.cos(E)-e)*np.sin(w)+np.sqrt(1-e*e)*np.sin(E)*np.cos(w)
