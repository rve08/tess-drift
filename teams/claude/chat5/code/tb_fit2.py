# Three-body fit, second version: the clock of the inner pair (T0, P, e cos w) is solved inside every evaluation, starts come from the simple light-travel fits
import sys,json,time,pickle;sys.path.insert(0,'code')
from tb_fit import *
import glight as gl
class TB2(TB):
    N2='m1 m2 m3 h di lnPo ho ko lo io dOm'.split()
    lo2=np.array([.1,.05,.03,-.5,-3,np.log(300),-.95,-.95,-30,1,-500]);hi2=np.array([4,4,8,.5,3,np.log(60000),.95,.95,30,179,500]);xs2=np.array([.1,.1,.1,.01,.1,.05,.1,.1,.2,10,20])
    def expand(s,p,inner=None):
        m1,m2,m3,h,di,lPo,ho,ko,lo,io,dO=p;dP,k,dM=inner if inner is not None else s.inner;return np.array([m1,m2,m3,dP,h,k,dM,di,lPo,ho,ko,lo,io,dO])
    def solve(s,p,inner,nit=4):
        inner=list(inner)
        for it in range(nit):
            q=s.expand(p,inner);ty,t,inc,dm=s.model(q)
            if len(t)<50 or not np.isfinite(t).all():return None
            A=[];b=[];O={}
            for j,(k,c) in enumerate((('p',0),('s',1))):
                x=t[ty==c];T0,P=s.ck[k];N=np.round((x-T0)/P);oc=(x-T0-N*P)*86400
                if len(x)<20:return None
                cy,o,e,tm=s.obs[k];m=np.interp(cy,N,oc);r=o-m;w=1/np.hypot(e,s.jit);A.append(np.c_[np.full(len(r),j==0),np.full(len(r),j==1),(tm-s.t0)/1000]*w[:,None]);b.append(r*w);O[k]=(N,oc,m,r)
            c,*_=np.linalg.lstsq(np.concatenate(A),np.concatenate(b),rcond=None);big=max(abs(c[0]),abs(c[1]),abs(c[2]))
            # primary time shift, period, spacing of the secondary (sign from the geometry: body 1 behind at w+nu=270 deg)
            inner[2]+=c[0];inner[0]+=c[2]/1000*s.P/86400/s.P*1e5;inner[1]+=-(c[1]-c[0])/86400/s.P*np.pi/2*s.sgn
            if big<.02:break
        return inner,(ty,t,inc),O
    def res2(s,p,full=False):
        n=len(s.obs['p'][0])+len(s.obs['s'][0])+(len(s.tt) if s.use_tilt else 0)+len(s.prior);bad=np.full(n,300.)
        if np.hypot(p[6],p[7])>.95:return bad
        z=s.solve(p,s.inner)
        if z is None:return bad
        inner,(ty,t,inc),O=z;s.last=inner;R=[np.clip(O[k][3]/np.hypot(s.obs[k][2],s.jit),-300,300) for k in 'ps']
        if s.use_tilt:im=np.interp(s.tt,t,inc);w=1/s.te**2;off=((s.tv-(im-s.i0))*w).sum()/w.sum();R.append((s.tv-(im-s.i0)-off)/s.te)
        R.append(np.array([(p[s.N2.index(k)]-v)/e for k,(v,e) in s.prior.items()]));R=np.concatenate(R);return (R,inner,(ty,t,inc),O) if full else R
    def fit2(s,p,inner,nfev=30):
        s.inner=list(inner);r=None
        for k in range(3):
            r=least_squares(s.res2,np.clip(p,s.lo2+1e-6,s.hi2-1e-6),bounds=(s.lo2,s.hi2),x_scale=s.xs2,max_nfev=nfev//3,diff_step=1e-5);s.res2(r.x);s.inner=list(s.last);p=r.x
        return r
def starts(S,n,seed):
    T=gl.tess(S.tic,'ps');r=gl.smc(T,None,'W',np_=6000,sw=6,seed=seed);X=r['X'];rng=np.random.default_rng(seed);out=[]
    for i in rng.permutation(len(X))[:n*4]:
        lP,e,ph,_,ap,as_,b,_,A,B=X[i];Po=np.exp(lP);K=np.hypot(A,B);we=np.arctan2(B,A);M12=S.prior['m1'][0]+S.prior['m2'][0];ai=K*C/86400
        ci=rng.uniform(-.98,.98);si=np.sqrt(1-ci*ci);m3=.5
        for _ in range(60):Mt=M12+m3;ao=(G*Mt*(Po/2/np.pi)**2)**(1/3);m3=ai*Mt/(ao*si);m3=min(m3,20)
        if not .05<m3<4:continue
        wo=we+np.pi;M0=ph+2*np.pi*(S.t0-r['tref'])/Po;out.append(np.array([S.prior['m1'][0],S.prior['m2'][0],m3,rng.normal()*.03,0.,lP,e*np.sin(wo),e*np.cos(wo),(M0+wo+np.pi)%(2*np.pi)-np.pi,np.degrees(np.arccos(ci)),rng.uniform(-180,180)]))
        if len(out)==n:break
    return out
if __name__=='__main__':
    t=int(sys.argv[1]);n=int(sys.argv[2]);sd=int(sys.argv[3]);Pr={k:tuple(v) for k,v in json.loads(sys.argv[4]).items()};S=TB2(t,Pr,file=sys.argv[5] if len(sys.argv)>5 else 'out/tilt_all.json');S.jit=3.;S.sgn=1.;B=[];t0=time.time()
    # which way does e cos w move the secondary?
    S.inner=[0.,0.,0.];p=np.array([S.prior['m1'][0],S.prior['m2'][0],1e-6+.0301,0,0,np.log(30000),0,0,0,90,0.]);d=[]
    for k in(0.,.001):
        S.inner=[0,k,0];ty,tt,inc,dm=S.model(S.expand(p));a=tt[ty==0];b=tt[ty==1];d.append(np.median([(x-a[a<x].max()) for x in b if (a<x).any()]))
    S.sgn=-1. if d[1]>d[0] else 1.;sp=(S.ck['s'][0]-S.ck['p'][0])%S.P;k0=(sp/S.P-.5)*np.pi/2*(1 if d[1]>d[0] else -1);print('k start',k0,'sgn',S.sgn)
    for i,p in enumerate(starts(S,n,sd)):
        r=S.fit2(p,[0,k0,0],24);B.append((2*r.cost,r.x,list(S.inner)));print(i,round(2*r.cost,1),round(time.time()-t0),'s',dict(zip(S.N2,[round(float(x),3) for x in r.x])),'Po',round(float(np.exp(r.x[5]))),'eo',round(float(np.hypot(r.x[6],r.x[7])),2),flush=True)
    B.sort(key=lambda b:b[0]);pickle.dump((B,S.sgn),open(f'out/tb2_{t}_{sd}.pkl','wb'));print('best',B[0][0])
