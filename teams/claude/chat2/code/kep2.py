# explicit Kepler inner orbit (free period near the eclipse period, e, w, T) then outer search on top
import json,csv,sys,numpy as np,collections
from scipy.optimize import least_squares
sys.argv=['x','tts','/tmp/none.json']
src=open('search.py').read().split("J=2.0")[0];exec(src)
T2=2*np.pi
def E_(M,e):
    E=M+e*np.sin(M)
    for _ in range(50):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def rv(t,P,e,w,tp):E=E_((T2*(t-tp)/P)%T2,e);f=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return np.cos(f+w)+e*np.cos(w)
def lin(X,y,w):q=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0];return q,((y-X@q)*w)
def basis(t,P,e,tp):E=E_((T2*(t-tp)/P)%T2,e);f=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return np.cos(f)+0*e,np.sin(f)
def fitinner(t,y,s,P0,jit=1.,rng=.03):
    w=1/np.hypot(s,jit);best=None
    for P in P0*np.linspace(1-rng,1+rng,121):
        for e in(0,.3,.55,.75,.88):
            for tp in np.arange(0,1,.125 if e else 1):
                a,b=basis(t,P,e,t[0]+tp*P);q,r=lin(np.c_[np.ones_like(t),a,b],y,w);c=(r**2).sum()
                if best is None or c<best[0]-1e-9: best=(c,P,e,t[0]+tp*P)
                if 'L' in globals(): pass
    out=[]
    for P in {best[1],P0}:
        for e in(best[2],.3,.6):
            for k in range(4):
                g=lambda p:lin(np.c_[(np.ones_like(t),)+basis(t,p[0],p[1],p[2])],y,w)[1]
                try:r=least_squares(g,[P,max(e,.02),best[3]+k*P/4],bounds=([P0*(1-rng*1.5),0,-1e5],[P0*(1+rng*1.5),.96,1e5]),x_scale=[P*.003,.1,P*.1])
                except Exception: continue
                out.append((2*r.cost,*r.x))
    return min(out+[best])
for tic in('140760434','259543079','41591173','349480752','167208380'):
    a=np.array(sorted(V[tic]));t,y,s=a.T;P0=EP[tic][1];cat=[r for r in rd(R+'tt/searches/TTS-0002/etv_ranked.csv') if r['tic']==tic][0]['period']
    b=fitinner(t,y,s,P0);w=1/np.hypot(s,1.);q,r=lin(np.c_[(np.ones_like(t),)+basis(t,*b[1:])],y,w)
    print(f"{tic} n{len(t)} eclipse P {P0:.4f} (catalogue {float(cat):.4f}) | inner Kepler: P {b[1]:.4f} e {b[2]:.3f} K {np.hypot(q[1],q[2]):.2f} chi2 {b[0]:.1f}",end=' | ')
    # outer on top: scan circular/eccentric with inner fixed shape, amplitudes free
    base=[np.ones_like(t),*basis(t,*b[1:])];res=[]
    for P in 1/np.arange(1/6000,1/60,.05/np.ptp(t)):
        for e in(0,.4,.7):
            for tp in np.arange(0,1,.1 if e else 1):
                q2,r2=lin(np.c_[tuple(base)+basis(t,P,e,t[0]+tp*P)],y,w);res.append(((r2**2).sum(),P,e))
    res.sort();print('with outer:',[tuple(np.round(x,1)) for x in res[:1]],'rms of residual without outer %.2f km/s, median err %.2f'%(np.std(r/w),np.median(s)))
