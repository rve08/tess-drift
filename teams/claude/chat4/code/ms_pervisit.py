# velocity of the bright star visit by visit, then orbit fit; also with Gaia's own numbers
import sys; from trip import *
def pv(S,E,T,vs,v0,span=60):
    d=S.d; B=TT[T][1]*rot(d.f,vs); G=np.arange(-span,span+.01,1.); out=[]
    for j in range(len(d.t)):
        w=d.w[j]*S.W; bb=(w*np.abs(B)**2).sum(); X=np.array([(np.real((w*np.conj(B*np.exp(-2j*np.pi*(v0+v)*d.f/V))*d.F[j]).sum()))**2/bb for v in G]); k=int(np.argmax(X)); k=min(max(k,1),len(G)-2); c=np.polyfit(G[k-1:k+2],X[k-1:k+2],2); out.append((v0-c[1]/2/c[0],1/np.sqrt(-c[0])))
    return np.array(out)
def fitorb(t,v,e,P0,e0,Tp0,w0,jit=1.,free=True):
    from scipy.optimize import least_squares
    def r(q):
        o=outer(t,q[0],np.clip(q[1],0,.95),q[2],q[3])[0]; D=np.c_[np.ones(len(t)),o]; W=1/np.hypot(e,jit); c,*_=np.linalg.lstsq(D*W[:,None],v*W,rcond=None); r.c=c; return (v-D@c)*W
    if free: z=least_squares(r,[P0,e0,Tp0,w0],x_scale=[50,.1,50,.3],bounds=([P0*.5,0,Tp0-P0,w0-7],[P0*2,.95,Tp0+P0,w0+7])); return 2*z.cost,z.x,r(z.x),r.c
    x=np.array([P0,e0,Tp0,w0]); y=r(x); return (y**2).sum(),x,y,r.c
if __name__=='__main__':
    import orb3d
    for tic,T,vs,v0 in (('142148228',6587,115.6,10),('264508409',4868,3,-18)):
        S=Gen(tic,orbit='gaia'); E=Fit(S); c=min((E.chi([(TT_,x,v0-K*S.out)]),TT_,x,K) for TT_ in TT for x in (vs,vs*1.1,vs*.9) for K in (-15,-6,0,6,15)); print('===',tic,c,'K_AB from delay %.2f'%S.Kab); T=c[1]
        p=pv(S,E,T,vs,v0); M=np.load(f'spec_{tic}.npz')['M']; o=S.o
        for nm,vv,ee in (('mine',p[:,0],p[:,1]),('Gaia published',M[:,1],M[:,2])):
            k=np.isfinite(vv); 
            for j in ((3.,) if tic[0]=='1' else (.3,)):
                x,q,r,cc=fitorb(S.d.t[k],vv[k],ee[k],o['P'],o['e'],o['Tp'],np.radians(o['w']),j,False); print('  %-15s Gaia orbit shape: chi2 %.1f/%d, bright star speed (against pair +) %.2f, mean %.2f, rms %.2f'%(nm,x,k.sum(),-cc[1],cc[0],np.std(r*np.hypot(ee[k],j))))
        print('  visits: t, mine, err, Gaia\n',np.round(np.c_[S.d.t,p,M[:,1],S.out][::2],2))
