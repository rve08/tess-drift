# Closer look at stars where clock and speeds agree and Gaia lists no outer orbit.
import sys,json,numpy as np;sys.path.insert(0,'claude');import joint_all as ja
from scipy.optimize import least_squares,brentq
from multiprocessing import Pool
R={r['tic']:r for r in json.load(open('data/joint_all.json'))}
def prep(tic):
    s=ja.Star(tic);r=R[tic];return s,r,r['jt'],max(r['jv'],.3)
def fitq(s,use,jt,jv,q0,ratio=None):
    """ratio=None: free velocity amplitude; ratio=1: velocities must equal c*d(delay)/dt"""
    def f(q,full=False):
        P,e,Tp,w=q[:4];Bt=ja.basis(s.tt,P,e,Tp,'t')@np.array([np.sin(w),np.cos(w)]);wt=1/np.hypot(s.oe,jt);R_=[]
        if ratio is None:
            c,rt=ja.lsq(np.c_[s.Dt,Bt],s.oc,wt);A=c[-1];R_.append(rt)
            if 'v' in use:
                Bv=ja.basis(s.tv,P,e,Tp,'v')@np.array([np.cos(w),np.sin(w)]);cv,rv=ja.lsq(np.c_[s.Dv,Bv],s.v,1/np.hypot(s.ve,jv));R_.append(rv)
            return (np.concatenate(R_),A) if full else np.concatenate(R_)
        k=2*np.pi*ja.C/(P*86400*np.sqrt(1-e*e));Bv=k*(ja.basis(s.tv,P,e,Tp,'v')@np.array([np.cos(w),np.sin(w)]))*ratio;wv=1/np.hypot(s.ve,jv)
        D=np.block([[s.Dt,np.zeros((s.nt,s.Dv.shape[1])),Bt[:,None]],[np.zeros((s.nv,s.Dt.shape[1])),s.Dv,Bv[:,None]]]);c,r=ja.lsq(D,np.r_[s.oc,s.v],np.r_[wt,wv]);return (r,c[-1]) if full else r
    b=least_squares(f,q0,bounds=([q0[0]*.4,0,-1e5,-20],[q0[0]*2.5,.95,1e5,20]),x_scale=[q0[0]*.02,.1,q0[0]*.05,.3],max_nfev=200);r,A=f(b.x,True);return b.x,2*b.cost,A,r
def mass(f,mab):return brentq(lambda m:m**3/(m+mab)**2-f,1e-4,200)
def boot(a):
    tic,seed,ratio=a;s,r,jt,jv=prep(tic);q0=[r['P'],r['e'],r['Tp'],np.radians(r['w'])]
    q,c,A,res=fitq(s,'tv',jt,jv,q0,ratio);rng=np.random.default_rng(seed);sg=np.r_[np.hypot(s.oe,jt),np.hypot(s.ve,jv)];m=np.r_[s.oc,s.v]-res*sg;out=[]
    for _ in range(40):
        y=m+rng.normal(size=len(m))*sg;o,v=s.oc,s.v;s.oc,s.v=y[:s.nt],y[s.nt:]
        try:qq,cc,AA,_r=fitq(s,'tv',jt,jv,q,ratio);out.append((*qq,abs(AA)))
        except Exception:pass
        s.oc,s.v=o,v
    return out
if __name__=='__main__':
    for tic in sys.argv[1:]:
        s,r,jt,jv=prep(tic);q0=[r['P'],r['e'],r['Tp'],np.radians(r['w'])];sign=1 if r['ratio']>0 else None
        print(f"\n=== {tic}  timing {s.tt.min():.0f}..{s.tt.max():.0f}  velocities {s.tv.min():.0f}..{s.tv.max():.0f} (n={s.nv}, inner harmonics {s.H})  scatter {jt:.0f} s, {jv:.1f} km/s")
        q,c,A,_=fitq(s,'tv',jt,jv,q0);print('free amplitude : P %.0f e %.2f A %.0f s chi2 %.1f'%(q[0],q[1],A,c))
        if sign:
            q1,c1,A1,res=fitq(s,'tv',jt,jv,q0,1);nv=np.concatenate([ja.lsq(s.Dv,s.v,1/np.hypot(s.ve,jv))[1]]);print('speeds fixed by the clock (ratio 1): P %.0f e %.2f A %.0f s w %.0f chi2 %.1f, velocity part %.1f; without outer orbit %.1f (n=%d)'%(q1[0],q1[1],A1,np.degrees(q1[3])%360,c1,(res[s.nt:]**2).sum(),(nv**2).sum(),s.nv))
        # timing-only orbit, then a look at the velocities it never saw
        best=None
        for P in np.array([.6,.8,1,1.25,1.6,2.2])*r['P']:
            for e in(.1,.4,.7):
                for ph in np.arange(0,1,.25):
                    try:x=fitq(s,'t',jt,jv,[P,e,s.tt.min()+ph*P,1.])
                    except Exception:continue
                    if best is None or x[1]<best[1]:best=x
        qt,ct,At,_=best;P,e,Tp,w=qt;Bv=ja.basis(s.tv,P,e,Tp,'v')@np.array([np.cos(w),np.sin(w)])*2*np.pi*ja.C*At/(P*86400*np.sqrt(1-e*e));wv=1/np.hypot(s.ve,jv)
        c2,r2=ja.lsq(np.c_[s.Dv,Bv],s.v,wv);cv=np.linalg.inv((np.c_[s.Dv,Bv]*wv[:,None]).T@(np.c_[s.Dv,Bv]*wv[:,None]));r0=ja.lsq(s.Dv,s.v,wv)[1];r1=ja.lsq(s.Dv,s.v-Bv,wv)[1]
        print('timing-only orbit P %.0f e %.2f A %.0f; velocities it never saw: chi2 no outer %.1f, predicted exactly %.1f, scaled %.1f with scale %.2f+-%.2f'%(P,e,abs(At),(r0**2).sum(),(r1**2).sum(),(r2**2).sum(),c2[-1],np.sqrt(cv[-1,-1])))
        pre=s.tv<s.tt.min()
        if pre.sum()>6:print('   velocities before the first TESS eclipse: %d of %d'%(pre.sum(),s.nv))
        with Pool(2) as p:B=np.array(sum(p.map(boot,[(tic,i,sign) for i in range(6)]),[]))
        f=(B[:,4]/499.0048)**3/(B[:,0]/365.2569)**2;print('bootstrap',len(B),{n:np.round(np.percentile(v,[16,50,84]),3).tolist() for n,v in(('P',B[:,0]),('e',B[:,1]),('A',B[:,4]),('f(m)',f))})
        fm=np.median(f);print('minimum third-star mass if the pair weighs 1.5 / 2 / 3 suns: %.2f / %.2f / %.2f'%tuple(mass(fm,m) for m in(1.5,2,3)))
        # leave out one velocity / one timing sector
        L=[]
        for i in range(s.nv):
            k=np.arange(s.nv)!=i;S=(s.tv,s.v,s.ve,s.Dv,s.nv);s.tv,s.v,s.ve,s.Dv,s.nv=s.tv[k],s.v[k],s.ve[k],s.Dv[k],s.nv-1
            c3,r3=ja.lsq(np.c_[s.Dv,ja.basis(s.tv,q[0],q[1],q[2],'v')@np.array([np.cos(q[3]),np.sin(q[3])])],s.v,1/np.hypot(s.ve,jv));r4=ja.lsq(s.Dv,s.v,1/np.hypot(s.ve,jv))[1];L.append(((r4**2).sum()-(r3**2).sum(),c3[-1]));s.tv,s.v,s.ve,s.Dv,s.nv=S
        L=np.array(L);print('leave one velocity out: improvement by the outer orbit stays between %.0f and %.0f, amplitude %.1f to %.1f km/s'%(L[:,0].min(),L[:,0].max(),L[:,1].min(),L[:,1].max()))
