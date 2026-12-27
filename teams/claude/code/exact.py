# For every flagged star: does the orbit from eclipse times alone predict Gaia's velocities? scale = +1 if Gaia sees the pair, negative if it sees the third star, 0 if unrelated.
import sys,json,csv,numpy as np;sys.path.insert(0,'claude');import detail as d,joint_all as ja
from multiprocessing import Pool
def one(tic):
    try:
        s=ja.Star(tic)
        if s.nt<9 or s.nv<8:return dict(tic=tic,nv=s.nv,nt=s.nt)
        jt=8.;best=None
        for it in range(2):
            best=None
            for g in ja.scan(s,'t',jt,1.,Pmin=60,Pmax=6000)[:5]:
                for e in(.15,.5):
                    try:x=d.fitq(s,'t',jt,1.,[g[1],e,g[3],1.])
                    except Exception:continue
                    if best is None or x[1]<best[1]:best=x
            q,c,A,res=best;jt=float(np.clip(ja.jitter(res*np.hypot(s.oe,jt),s.oe,hi=400),3,None))
        r0=ja.lsq(s.Dt,s.oc,1/np.hypot(s.oe,jt))[1];P,e,Tp,w=q;Bv=ja.basis(s.tv,P,e,Tp,'v')@np.array([np.cos(w),np.sin(w)])*2*np.pi*ja.C*A/(P*86400*np.sqrt(1-e*e))
        jv=s.jv0
        for _ in range(4):
            wv=1/np.hypot(s.ve,jv);D=np.c_[s.Dv,Bv];c,r=ja.lsq(D,s.v,wv);jv=max(ja.jitter(r/wv,s.ve,hi=60),.2)
        wv=1/np.hypot(s.ve,jv);c,r2=ja.lsq(D,s.v,wv);cv=np.linalg.pinv((D*wv[:,None]).T@(D*wv[:,None]));n0=ja.lsq(s.Dv,s.v,wv)[1];ex=ja.lsq(s.Dv,s.v-Bv,wv)[1]
        return dict(tic=tic,nt=s.nt,nv=s.nv,P=P,e=e,A=abs(A),cyc=np.ptp(s.tt)/P,dt=(r0**2).sum()-c_(best),jt=jt,jv=jv,scale=c[-1],err=float(np.sqrt(cv[-1,-1])),none=(n0**2).sum(),exact=(ex**2).sum(),scaled=(r2**2).sum(),Kpred=float(np.ptp(Bv)/2))
    except Exception as x:return dict(tic=tic,note=repr(x)[:90])
def c_(b):return b[1]
if __name__=='__main__':
    T=[r['tic'] for r in csv.DictReader(open('/mnt/user-data/outputs/tess-drift/teams/claude/shared/flagged.csv'))]
    with Pool(2) as p:R=p.map(one,T,chunksize=1)
    json.dump(R,open('data/exact.json','w'),default=float);G=[r for r in R if 'scale' in r and r['cyc']>.8 and r['dt']>40];print('stars',len(R),'usable timing orbit',len(G))
    for r in sorted(G,key=lambda r:-abs(r['scale'])/r['err']):print(f"{r['tic']:>11} P {r['P']:6.0f} e {r['e']:.2f} A {r['A']:5.0f}s cycles {r['cyc']:4.1f} | predicted speed +-{r['Kpred']:5.1f} km/s | scale {r['scale']:6.2f} +- {r['err']:.2f} ({abs(r['scale'])/r['err']:.1f} sigma) | chi2 none {r['none']:.0f} exact {r['exact']:.0f} scaled {r['scaled']:.0f} n={r['nv']} jv {r['jv']:.1f}")
