import sys,numpy as np,pandas as pd; sys.path.insert(0,'/home/claude/tess-drift/bulk/tb'); sys.path.insert(0,'/home/claude/tess-drift/bulk')
from tbfit import *; import gam,time
from confirm_g import orbit
sid=458889050537771648; tic=445629492; T=gam.table(); e=pd.read_csv(W+'eb_g15.csv').drop_duplicates('source_id').set_index('source_id').loc[sid]; t,y,er,dv,i=gam.centre(sid,e.frequency,e.reference_time,e.derived_primary_ecl_phase,T[sid]); trv=t+BT
R=singles(tic,e); print('single eclipses',len(R)); print(np.round(R[:,[0,1,2,4,3,5]]*np.array([1,1,1,1,86400,1]),4)); np.save('t445_ecl.npy',R)
te=R[:,2]; ee=np.hypot(R[:,3],12/86400); kd=R[:,0].astype(int); P1=1/e.frequency; T1=BT+e.reference_time+e.derived_primary_ecl_phase*P1; t0=1800.; n0=np.round((t0-T1)/P1); T1+=n0*P1; B=np.stack([np.ones(len(t)),(dv-dv.mean())/100.])
def model(p): return run(np.r_[1.541,1.716,p],t0,trv.min()-3,3640,trv)
def res(p,full=False):
    if not(0<np.hypot(p[3],p[4])<.5 and np.hypot(p[7],p[8])<.8 and .05<p[0]<5): return np.full(len(te)+len(t),1e7)
    E,Tt,g=model(p); r=[]
    for a,k in zip(te,kd):
        z=E[E[:,1]==k][:,0]; r.append((a-z[np.argmin(np.abs(z-a))]))
    s=np.hypot(er,1.2); G=np.vstack([B]); c,*_=np.linalg.lstsq((G/s).T,(y-g)/s,rcond=None); rv=(y-g-c@G)/s
    return (np.array(r),rv,E,Tt,g,c) if full else np.r_[np.array(r)/ee,rv]
def pre(p):
    """steady part first: shift the pair's own period and start until the model keeps pace"""
    p=p.copy()
    for _ in range(6):
        E,Tt,g=model(p); r=[]; n=[]
        for a,k in zip(te,kd):
            z=E[E[:,1]==k][:,0]; r.append(a-z[np.argmin(np.abs(z-a))]); n.append((a-t0)/p[1])
        c=np.polyfit(n,r,1); p[1]+=c[0]; p[2]+=c[1]
        if abs(c[0])<1e-6: break
    return p
best=[]; tt0=time.time(); rng=np.random.default_rng(0)
for P2 in (107.9,108.1,108.25,108.4,108.6):
    for tc in (1761.7-3,1761.7,1761.7+3):
        for w in (0.3,2.4,4.5):
            p0=pre(np.array([.8,P1,T1,.001,.001,P2,tc,.07*np.cos(w),.07*np.sin(w)])); s=least_squares(res,p0,x_scale=[.2,1e-3,5e-3,5e-3,5e-3,.2,2.,.05,.05],loss='soft_l1',f_scale=3.,max_nfev=40); best.append((s.cost,s.x)); 
    print(P2,'%.0f s'%(time.time()-tt0),'best so far %.1f'%min(b[0] for b in best),flush=True)
best.sort(key=lambda b:b[0])
for c,p in best[:5]:
    s=least_squares(res,p,x_scale=[.2,1e-3,5e-3,5e-3,5e-3,.2,2.,.05,.05],max_nfev=200); r,rv,E,Tt,g,_c=res(s.x,True); print('chi2 %.1f (eclipses %.1f of %d, speeds %.1f of %d)'%(2*s.cost,np.sum((r/ee)**2),len(r),np.sum(rv**2),len(rv)),'m3 %.3f P1 %.5f e1 %.4f P2 %.3f Tc %.2f e2 %.3f w2 %.0f'%(s.x[0],s.x[1],np.hypot(s.x[3],s.x[4]),s.x[5],s.x[6],np.hypot(s.x[7],s.x[8]),np.degrees(np.arctan2(s.x[8],s.x[7]))%360)); print('   eclipse leftovers (s)',np.round(r*86400).astype(int))
np.save('t445_best.npy',s.x if False else best[0][1])
