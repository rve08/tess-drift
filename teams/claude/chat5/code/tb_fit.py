# Full three-body fit to eclipse times (primary and secondary, per sector) and tilt per sector
import sys,json,time,pickle;sys.path.insert(0,'code')
from tb_test import run
from common import *
from scipy.optimize import least_squares
D2R=np.pi/180;CK=pickle.load(open('data/clocks.pkl','rb'));G=2.9591220828559110e-4;C=173.14463267424
class TB:
    def __init__(s,tic,prior,file='out/tilt_all.json',t0=2600.,use_tilt=True):
        s.tic=tic;s.t0=t0;ck=CK[tic]['ck'];s.ck={ty:(ck[ty][0],ck[ty][1]) for ty in ck};s.P=ck['p'][1];d=TM[TM.tic==tic];s.obs={}
        for ty in 'ps':
            q=d[d.type==ty];T0,P=s.ck[ty];oc=q.oc_seconds.values;t=q.time_btjd.values;s.obs[ty]=((t-oc/86400-T0)/P,oc,np.hypot(q.err_seconds.values,3.),t)
        r=[x for x in json.load(open(file)) if x['tic']==tic][0];s.i0=float(np.degrees(np.arccos(r['ci'])));z=[(ty,t,v,e) for ty,sec,t,v,e,A,n in r['sec'] if np.isfinite(e) and e>0];m={ty:np.median([x[3] for x in z if x[0]==ty]) for ty in 'ps'};z=[x for x in z if x[3]<6*m[x[0]]]
        s.tt=np.array([x[1] for x in z]);s.tv=np.array([x[2] for x in z]);s.te=np.array([x[3] for x in z]);s.prior=prior;s.use_tilt=use_tilt;s.ta=min(d.time_btjd)-20;s.tb=max(d.time_btjd)+20
        s.names='m1 m2 m3 dP h k dM di lnPo ho ko lo io dOm'.split()   # h,k = e sin w, e cos w; lo = mean longitude of the outer orbit; di offset from i0
    def el(s,q):
        m1,m2,m3,dP,h,k,dM,di,lPo,ho,ko,lo,io,dO=q;e=np.hypot(h,k);w=np.arctan2(h,k);eo=np.hypot(ho,ko);wo=np.arctan2(ho,ko);P=s.P*(1+dP*1e-5);T0=s.ck['p'][0]
        # inner orbit: body 1 is eclipsed at primary (body 2 in front). vector 1->2 has z<0 then: true anomaly + w = 270 deg
        nu=1.5*np.pi-w;E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2));M=E-e*np.sin(E);N=round((s.t0-T0)/P);Tc=T0+N*P+dM/86400.;M0=M+2*np.pi*(s.t0-Tc)/P
        return [m1,m2,m3,P,e,w,M0,(s.i0+di)*D2R,0.,np.exp(lPo),eo,wo,lo-wo,io*D2R,dO*D2R]
    def model(s,q,ta=None,tb=None):
        return run(s.el(q),s.t0,ta or s.ta,tb or s.tb)
    def res(s,q,full=False):
        bad=np.full(len(s.obs['p'][0])+len(s.obs['s'][0])+(len(s.tt) if s.use_tilt else 0)+len(s.prior)+1,1e3)
        if np.hypot(q[9],q[10])>.93 or np.hypot(q[4],q[5])>.6 or min(q[:3])<=0:return bad
        ty,t,inc,dm=s.model(q)
        if len(t)<50 or not np.isfinite(t).all():return bad
        R=[];O={}
        for k,c in(('p',0),('s',1)):
            x=t[ty==c];T0,P=s.ck[k];N=np.round((x-T0)/P);oc=(x-T0-N*P)*86400;cy,o,e,_=s.obs[k]
            if len(x)<20:return bad
            m=np.interp(cy,N,oc);R.append((o-m)/e);O[k]=(N,oc,m)
        L=3*86400./86400 if False else 0
        if s.use_tilt:
            im=np.interp(s.tt,t,inc);w=1/s.te**2;off=((s.tv-(im-s.i0))*w).sum()/w.sum();R.append((s.tv-(im-s.i0)-off)/s.te)
        pr=[(q[s.names.index(n)]-v)/e for n,(v,e) in s.prior.items()]
        R=np.concatenate([np.clip(r,-200,200) for r in R]+[pr,[0.]])
        return (R,O,(t,inc)) if full else R
    def start(s,rng,Po,shift=0.):
        """random start: outer period given, inner clock corrected by a straight line and the light-travel wave fitted linearly"""
        eo=rng.uniform(.05,.75);wo=rng.uniform(0,2*np.pi);io=np.degrees(np.arccos(rng.uniform(-.95,.95)));q=[*[v for v,e in (s.prior.get(n,(.7,.3)) for n in('m1','m2'))],rng.uniform(.25,1.3),0,rng.normal()*.02,rng.normal()*.02,0,0,np.log(Po),eo*np.sin(wo),eo*np.cos(wo),rng.uniform(0,2*np.pi),io,rng.uniform(-180,180)];return np.array(q)
    lo=np.array([.1,.05,.03,-60,-.5,-.5,-9000,-3,np.log(200),-.93,-.93,-20,0,-400]);hi=np.array([4,4,6,60,.5,.5,9000,3,np.log(40000),.93,.93,20,180,400]);xs=np.array([.1,.1,.1,1,.01,.01,50,.1,.05,.1,.1,.2,10,20])
    def fit(s,q,nfev=40):return least_squares(s.res,np.clip(q,s.lo+1e-6,s.hi-1e-6),bounds=(s.lo,s.hi),x_scale=s.xs,max_nfev=nfev,loss='linear',diff_step=1e-6)
if __name__=='__main__':
    t=int(sys.argv[1]);n=int(sys.argv[2]);sd=int(sys.argv[3]);Pr=json.loads(sys.argv[4]);S=TB(t,{k:tuple(v) for k,v in Pr.items()},file=sys.argv[5] if len(sys.argv)>5 else 'out/tilt_all.json');rng=np.random.default_rng(sd);B=[];t0=time.time()
    for i in range(n):
        q=S.start(rng,np.exp(rng.uniform(np.log(1500),np.log(9000))))
        try:r=S.fit(q,25)
        except Exception as x:print('x',repr(x)[:80]);continue
        B.append((2*r.cost,r.x));print(i,round(2*r.cost,1),round(time.time()-t0),'s',dict(zip(S.names,np.round(r.x,3))),flush=True)
    B.sort(key=lambda b:b[0]);pickle.dump(B,open(f'out/tb_{t}_{sd}.pkl','wb'));print('best',B[0][0])
