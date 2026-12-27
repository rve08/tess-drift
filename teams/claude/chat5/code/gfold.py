import sys,csv;sys.path.insert(0,'code')
import numpy as np
def rd(n,b='g'):
    L=[]
    for r in csv.DictReader(open(f'gaia/{n}.csv')):
        try:t,f,e=(float(r[f'{b}_{k}']) for k in('obs_time','flux','flux_error'))
        except ValueError:continue
        if np.isfinite(t+f+e) and f>0:L.append((t-1802.5 if t<4000 else t,f,e))
    return np.array(L)
if __name__=='__main__':
    for n,P,T0 in (('158635832x',.8048974,.23140801),('443494454x',.5827019,.1820943)):
        d=rd(n);t,f,e=d.T;y=f/np.median(f);x=((t-T0)/P+.5)%1-.5;print(n,len(t),'visits scatter %.3f err %.4f'%(y.std(),np.median(e/f)));o=np.argsort(y)[:14];print('  faintest:',[(round(y[i],3),round(x[i],3)) for i in o])
        # free search near the TESS period: harmonics fit
        B=[]
        for p in P*(1+np.linspace(-6e-4,6e-4,6001)):
            ph=2*np.pi*(t/p);A=np.stack([np.ones_like(t)]+[g(k*ph) for k in(1,2,3,4) for g in(np.cos,np.sin)],1);q=np.linalg.lstsq(A,y,rcond=None)[0];B.append((((y-A@q)**2).sum(),p))
        c0=((y-y.mean())**2).sum();b=min(B);rng=np.random.default_rng(0);N=[]
        for _ in range(40):
            z=rng.permutation(y);N.append(1-min(((z-A_@np.linalg.lstsq(A_,z,rcond=None)[0])**2).sum() for A_ in [np.stack([np.ones_like(t)]+[g(k*2*np.pi*t/p) for k in(1,2,3,4) for g in(np.cos,np.sin)],1) for p in P*(1+np.linspace(-6e-4,6e-4,401))])/c0)
        print('  best period %.6f explains %.2f; shuffled max %.2f'%(b[1],1-b[0]/c0,max(N)))
