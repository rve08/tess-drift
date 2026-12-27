# eclipse times and Gaia positions: does one orbit do both? (rule: RULE_positions.md)
import sys,csv,json,time,os,numpy as np;sys.path.insert(0,'/home/claude/rv/et')
from scipy.optimize import least_squares
from rvonly import E_;import posfit
T2=2*np.pi;U='/mnt/user-data/uploads/tess-drift/teams/claude/'
SID={'32000625':'4642053159495176576','141685465':'5265856885329446400','268404844':'2303364679941284224','278296621':'5206772708160816128','30313682':'4661764448060940416','198076334':'4681673648683533568','278861826':'5484778171633161088','280321964':'542114173716096000','396486931':'572053398603065728'}
def times(tic):
    if tic=='280321964': o=[(r['t'],r['oc'],r['err']*86400,r['type']==2) for r in json.load(open(f'/home/claude/rv/et/{tic}.json'))]
    else: o=[(float(r['time_btjd']),float(r['oc_seconds']),float(r['err_seconds']),r['type']=='s') for f in('times.csv','times_extended.csv') for r in csv.DictReader(open(U+f)) if r['tic']==tic]
    a=np.array(o,float);a[:,2]=np.hypot(a[:,2],8.);return a
class D:
    def __init__(S,T,V,kt=1.,kp=1.):
        S.t,S.y,s,sec=T.T;S.wt=kt/s;S.X0=np.c_[sec<1,sec>0,(S.t-2600)/1000].astype(float)
        if sec.sum()<1 or sec.min()>0: S.X0=S.X0[:,[0 if sec.sum()<1 else 1,2]]
        S.pt,psi,pf,S.pw,pe=np.array([v[:5] for v in V]).T;S.wp=kp/np.hypot(pe,.1);S.s,S.c=np.sin(psi),np.cos(psi);yr=(S.pt-1200)/365.25;S.B=np.c_[S.s,S.c,pf,yr*S.s,yr*S.c];S.yr=yr
        # project out the linear parts once
        S.Qt=np.linalg.qr(S.X0*S.wt[:,None])[0];S.zt=S.pj(S.Qt,S.y*S.wt);S.Qp=np.linalg.qr(S.B*S.wp[:,None])[0];S.zp=S.pj(S.Qp,S.pw*S.wp)
    @staticmethod
    def pj(Q,x): return x-Q@(Q.T@x)
    def xz(S,t,P,e,tp):
        E=E_((T2*(t-tp)/P)%T2,e);return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)
    def rt(S,p,w=None):
        x,z=S.xz(S.t,*p);H=np.c_[z,x] if w is None else (np.cos(w)*z+np.sin(w)*x)[:,None];H=S.pj(S.Qt,H*S.wt[:,None]);q=np.linalg.lstsq(H,S.zt,rcond=None)[0];return S.zt-H@q,q
    def rp(S,p,w=None,O=None):
        x,z=S.xz(S.pt,*p)
        if w is None: H=np.c_[x*S.c,x*S.s,z*S.c,z*S.s]
        else:
            u=x*np.cos(w)-z*np.sin(w);v=x*np.sin(w)+z*np.cos(w);H=np.c_[u*(S.c*np.cos(O)+S.s*np.sin(O)),v*(-S.c*np.sin(O)+S.s*np.cos(O))]
        H=S.pj(S.Qp,H*S.wp[:,None]);q=np.linalg.lstsq(H,S.zp,rcond=None)[0];return S.zp-H@q,q
    def full_plx(S,p,w,O):
        x,z=S.xz(S.pt,*p);u=x*np.cos(w)-z*np.sin(w);v=x*np.sin(w)+z*np.cos(w);X=np.c_[S.B,u*(S.c*np.cos(O)+S.s*np.sin(O)),v*(-S.c*np.sin(O)+S.s*np.cos(O))];q=np.linalg.lstsq(X*S.wp[:,None],S.pw*S.wp,rcond=None)[0];return q
GP=np.geomspace(150,9000,24)
def best(d,mode,grid=GP):
    out=[]
    for P in grid:
        b=None
        for e in(.15,.55):
            for k in range(5):
                f=(lambda q:d.rt(q)[0]) if mode=='t' else (lambda q:d.rp(q)[0]) if mode=='p' else (lambda q:np.r_[d.rt(q)[0],d.rp(q)[0]])
                try:r=least_squares(f,[P,e,2000+k*P/5],bounds=([P*.85,0,-1e5],[P*1.18,.93,1e5]),x_scale=[P*.02,.1,P*.1],max_nfev=25)
                except Exception: continue
                if b is None or r.cost<b.cost:b=r
        out.append((2*b.cost,*b.x))
    return sorted(out)
def tied(d,cand):
    R=[]
    for c in cand:
        p=c[1:4];_,q=d.rt(p);w0=np.arctan2(q[1],q[0])
        for O in np.arange(0,2*np.pi,np.pi/4):
            try:r=least_squares(lambda q:np.r_[d.rt(q[:3],q[3])[0],d.rp(q[:3],q[3],q[4])[0]],[*p,w0,O],bounds=([p[0]*.8,0,-1e5,-20,-20],[p[0]*1.25,.93,1e5,20,20]),x_scale=[p[0]*.02,.1,p[0]*.1,.3,.3],max_nfev=40)
            except Exception: continue
            R.append((2*r.cost,*r.x))
    return min(R)
def deg3(d):
    H=np.c_[tuple(d.yr**k*f for k in(2,3) for f in(d.s,d.c))]*d.wp[:,None];H=d.pj(d.Qp,H);q=np.linalg.lstsq(H,d.zp,rcond=None)[0];r=d.zp-H@q;return (r**2).sum()
def one(ta,tb,verbose=False):
    T=times(ta);V=posfit.load(f'/home/claude/rv/et/astro/{SID[tb]}_EPOCH_ASTROMETRY.csv');d=D(T,V);a=best(d,'t')[0];b=best(d,'p')[0];kt=min(1,np.sqrt(max(1,len(T)-8)/a[0]));kp=min(1,np.sqrt(max(1,len(V)-12)/b[0]))
    d=D(T,V,kt,kp);u=best(d,'b');c=tied(d,u[:8]);D_=c[0]-a[0]*kt**2-b[0]*kp**2;w=c[4];q=d.full_plx(c[1:4],w,c[5]);rt,qt=d.rt(c[1:4],w);A=qt[0]
    if A<0: w+=np.pi;A=-A
    line=(d.zp**2).sum();j3=deg3(d);cp=(d.rp(c[1:4],c[4],c[5])[0]**2).sum();inc=np.degrees(np.arccos(np.clip(q[6]/q[5],-1,1)))
    return dict(times=ta,pos=tb,D=D_,P=c[1],e=c[2],tp=c[3],w=np.degrees(w)%360,A=A,plx=q[2],a_mas=abs(q[5]),a_AU=abs(q[5])/q[2],i=inc,node=np.degrees(c[5])%180,nt=len(T),nv=len(V),kt=kt,kp=kp,chi_t=a[0]*kt**2,P_t=a[1],P_p=b[1],e_p=b[2],line=line,jerk=j3,pos_orbit=cp,rms=float(np.std(d.rp(c[1:4],c[4],c[5])[0]/d.wp)))
if __name__=='__main__':
    part=int(sys.argv[1]);S=[s for s in SID if not SID[s].startswith('SID') and os.path.exists(f'/home/claude/rv/et/astro/{SID[s]}_EPOCH_ASTROMETRY.csv')];J=[(s,s) for s in S]+[(a,b) for a in S for b in S if a!=b];t0=time.time();out=[]
    for i,(a,b) in enumerate(J):
        if i%2!=part: continue
        x=one(a,b);out.append(x);json.dump(out,open(f'posx_{part}.json','w'),default=float);print(('RIGHT ' if a==b else 'wrong ')+' '.join(f'{k} {v:.4g}' if isinstance(v,float) else f'{k} {v}' for k,v in x.items()),round(time.time()-t0),'s',flush=True)
