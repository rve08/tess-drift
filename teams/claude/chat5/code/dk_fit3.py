# joint fit of light + Gaia positions (+ speeds) for the dark-object models of RULE_what_is_it.md
import sys,ctypes,numpy as np,pandas as pd,time
sys.path.insert(0,'/root/work/code')
import ap,dk_orb
from scipy.optimize import differential_evolution,minimize
C=ctypes.CDLL('/root/work/code/dk2.so');dp=np.ctypeslib.ndpointer(float,flags='C');cd=ctypes.c_double;ci=ctypes.c_int
C.setup.argtypes=[cd];C.setup.restype=None;C.setup(.5)
C.ring.argtypes=[ci,dp,dp,cd,dp,dp];C.ring.restype=None
C.band.argtypes=[ci,dp,dp,cd,cd,cd,dp,dp,dp];C.band.restype=None
C.tail.argtypes=[ci,dp,cd,cd,dp,ci,dp,dp];C.tail.restype=None
C.kep.argtypes=[ci,dp,cd,cd,cd,dp,dp];C.kep.restype=None
S=pd.read_pickle('/root/work/nob/dk_orb.pkl')
CF=dict(A=dict(sid=5404908173836312448,P=583.64,T=1116.5,plx=.48379,m1=2.16,R1=(5.,.6)),B=dict(sid=427087807010098048,P=240.452,T=1100.19,plx=.47701,m1=2.0,R1=(3.7,.3)))
def rv_A():
    r=pd.read_csv('/mnt/user-data/uploads/tess-drift/teams/deepseek3/cache/odd/gaia/5404908173836312448_RV.csv');r=r[r.radial_velocity.notna()&(r.rv_validity_flag.astype(str).str.lower()=='true')];t,v,e=r.obs_time_rv.values.astype(float)-1802.5,r.radial_velocity.values.astype(float),r.radial_velocity_error.values.astype(float);k=np.abs(v-np.median(v))<5*1.4826*np.median(np.abs(v-np.median(v)));return t[k],v[k],np.hypot(e[k],8.)
# free numbers: name -> (low, high). ln_ = natural log
SH=dict(a=dict(ln_R2=(0,5.3)),
 b=dict(ln_R=(1.5,5.3),ln_q=(-4.6,0),th=(-1.571,1.571),ln_t=(-2.5,4),ln_s=(-1.2,3.2)),
 b2=dict(ln_R=(1.5,5.3),ln_q=(-4.6,0),th=(-1.571,1.571),ln_t=(-2.5,4),ln_s=(-1.2,3.2),hole=(.02,.97)),
 c=dict(phi=(0,6.2832),h1=(-1,1),ln_s1=(-1.2,4),ln_tb=(-3,3)),
 c2=dict(phi=(0,6.2832),h1=(-1,1),ln_s1=(-1.2,4),ln_tb=(-3,3),ln_w=(-2,5),ln_s2=(-1.2,4)),
 d=dict(ln_td=(-3,3),ln_sf=(-3,2.5),ln_L=(-1.5,4.5),f=(.05,.999)),
 d2=dict(ln_td=(-3,3),ln_sf=(-3,2.5),ln_L=(-1.5,4.5),f=(.05,.999),k1=(-4,1),c1=(28,60),a1=(.5,3.8),b1=(0,3.5),k2=(-4,1),c2=(65,100),a2=(.5,3.8),b2=(0,3.5)),
 e2=dict(k1=(-4,1),c1=(28,60),a1=(.5,3.8),b1=(0,3.5),k2=(-4,1),c2=(65,100),a2=(.5,3.8),b2=(0,3.5)))
class Fit:
    def __init__(s,star,parts,data=None,laps=None,ext=0.,grav=True):
        s.grav=grav
        s.star=star;c=s.c=CF[star];d=(pd.read_pickle(f'/root/work/nob/dk_{star}.pkl') if data is None else data).reset_index(drop=True)
        s.T=c['T'];x=(d.t.values-s.T)/c['P'];s.lap=(np.round(x) if star=='A' else np.floor(x+.3)).astype(int)
        s.parts=parts;s.d=d;s.t=d.t.values.copy();s.m=d.dm.values.copy();s.sig=np.hypot(d.s.values,ext*(s.infade()));s.use=np.ones(len(d),bool) if laps is None else np.isin(s.lap,laps)
        s.o=dk_orb.Orb(c['sid'],c['P'],c['T'],0,c['plx'],rv_A() if star=='A' else None,floor=S['FL'][star]);s.names=['h','k','cosi','Tc','P','R1'];s.bd=[(-.8,.8),(-.8,.8),(-.3,.3),(s.T-25,s.T+25),(c['P']-1.5,c['P']+1.5),(c['R1'][0]-3*c['R1'][1],c['R1'][0]+3*c['R1'][1])]
        for p in parts:
            for n,b in SH[p].items():s.names.append(n);s.bd.append(b)
        s.k=len(s.names);s.cams=sorted(d.cam.unique());s.laps=sorted(set(s.lap));s.off=np.zeros(len(s.laps));s.li=np.searchsorted(s.laps,s.lap)
        s.design()
    def infade(s):
        x=((s.d.t.values-s.T)/s.c['P']+.3)%1-.3;return (np.abs(x)<.05) if s.star=='A' else ((np.abs(x)<.03)|((x>.05)&(x<.5)))
    def design(s):
        W=s.use/s.sig;D=np.c_[tuple([(s.d.cam.values==c)*1. for c in s.cams]+[(s.lap==l)*1. for l in s.laps])]*W[:,None];nc=len(s.cams);pr=np.diag([1/.3]*nc+[1/.06]*len(s.laps));s.W=W;A=np.vstack([D,pr]);s.Q,R=np.linalg.qr(A);s.Dm=D;s.A=A
    def orbit(s,q,t):
        h,k,cosi,Tc,P=q[:5];e=h*h+k*k;w=np.arctan2(k,h);Tp=dk_orb.Tperi(Tc,P,e,w);X=np.empty_like(t);Y=np.empty_like(t);C.kep(len(t),t,P,e,Tp,X,Y);cw,sw=np.cos(w),np.sin(w);return X*cw-Y*sw,(X*sw+Y*cw)*cosi,(X*sw+Y*cw)   # along the line of nodes, across it, depth (away) in units of the orbit
    def light(s,q,t=None,a1=None,lap=None,off=None,split=False):
        g=dict(zip(s.names,q));full=t is None;t=s.t if full else np.ascontiguousarray(t,float);li=s.li if full else lap;off=s.off if off is None else off
        if a1 is None:a1=s.o_eval(q)[1]
        u,v,z=s.orbit(q,t);R1=g['R1'];f=a1**3/(g['P']/365.25)**2/215.03**3;m1=s.c['m1'];m=.6
        for _ in range(40):m=(f*(m1+m)**2)**(1/3)
        ar=a1*(m1+m)/m;dy=off[li] if li is not None else np.zeros(len(t));F=np.ones(len(t));T=[];s.info=dict(a1=a1,a=ar,m2=m)
        for p in s.parts:
            G=np.ones(len(t))
            if p in('a','b','b2'):
                k=z>0;X=np.ascontiguousarray(u[k]*ar);Y=np.ascontiguousarray(v[k]*ar+(dy[k] if len(s.parts)==1 else 0.));H=np.empty(k.sum())
                par=np.array([np.exp(g['ln_R2']),1.,0.,60.,.25,0.]) if p=='a' else np.array([np.exp(g['ln_R']),np.exp(g['ln_q']),g['th'],np.exp(g['ln_t']),np.exp(g['ln_s']),np.exp(g['ln_R'])*g['hole'] if p=='b2' else 0.])
                C.ring(len(X),X,Y,R1,par,H);G[k]=H
            elif p in('c','c2'):
                par=np.array([g['h1']*a1*1.6,np.exp(g['ln_s1']),np.exp(g['ln_tb']),0.,-1.])
                if p=='c2':par[3]=par[0]+np.exp(g['ln_w']);par[4]=np.exp(g['ln_s2'])
                C.band(len(t),np.ascontiguousarray(u*a1),np.ascontiguousarray(v*a1),R1,np.cos(g['phi']),np.sin(g['phi']),par,np.ascontiguousarray(dy),G)
            else:
                P=g['P'];D=((t-g['Tc'])/P+.15)%1*P-.15*P;vv=2*np.pi*ar/P
                hd=[np.exp(g['ln_td']),np.exp(g['ln_sf']),np.exp(g['ln_L']),g['f']] if p!='e2' else [0.,1.,1.,.999]
                cl=[np.exp(g['k1']),g['c1'],np.exp(g['a1']),np.exp(g['b1']),np.exp(g['k2']),g['c2'],np.exp(g['a2']),np.exp(g['b2'])] if p in('d2','e2') else []
                C.tail(len(t),np.ascontiguousarray(D),R1,vv,np.array(hd+cl),len(cl)//4,np.ascontiguousarray(dy),G)
            T.append(G);F=F*G
        return (F,T) if split else F
    def o_eval(s,q):
        s.o.P=q[4];r=s.o.lp(q[:4],True)
        if not isinstance(r,tuple):return (-np.inf,np.nan)
        return r[0],r[1]/s.c['plx']*215.03
    def chi(s,q,off=None,parts=False):
        L,a1=s.o_eval(q)
        if not np.isfinite(L):return 1e9
        F=s.light(q,a1=a1,off=off);y=np.r_[(s.m+2.5*np.log10(np.maximum(F,1e-3)))*s.W,np.zeros(len(s.cams)+len(s.laps))];c=(y@y)-((s.Q.T@y)**2).sum();R=s.c['R1'];g=dict(zip(s.names,q))
        pr=((q[5]-R[0])/R[1])**2+((q[4]-s.c['P'])/1.)**2*0
        if s.grav and s.parts[0] in('b','b2'):      # the disc (edge plus 2 softness lengths) must fit in the largest stable orbits, 6.5% error of that formula
            rl,mu=s.limits();e=q[0]**2+q[1]**2;rs=rl*.733*(1-e)**1.2*mu**.07;R_=np.exp(g['ln_R'])+2*np.exp(g['ln_s']);pr+=max(0,(R_/rs-1)/.065)**2
        return (c,-2*L,pr) if parts else c-2*L+pr
    def limits(s):
        i=s.info;q=i['m2']/s.c['m1'];mu=i['m2']/(i['m2']+s.c['m1']);re=.49*q**(2/3)/(.6*q**(2/3)+np.log(1+q**(1/3)));return i['a']*re,mu
    def coef(s,q):
        F=s.light(q);y=np.r_[(s.m+2.5*np.log10(np.maximum(F,1e-3)))*s.W,np.zeros(len(s.cams)+len(s.laps))];return np.linalg.lstsq(s.A,y,rcond=None)[0]
    def fit(s,seed=0,pop=12,gens=250,x0=None):
        r=np.random.default_rng(seed);n=max(40,pop*s.k//2);lo=np.array([b[0] for b in s.bd]);hi=np.array([b[1] for b in s.bd]);I=lo+(hi-lo)*r.random((n,s.k));ch=S['CH'][s.star];j=r.integers(0,len(ch),n);I[:,:4]=ch[j,:4];I[:,4]=s.c['P']+.3*r.normal(size=n);I[:,5]=s.c['R1'][0]+s.c['R1'][1]*r.normal(size=n)*.7
        if s.parts[0] in('c','c2'):I[:,3]=s.T+8*r.normal(size=n)
        if x0 is not None:
            for i,x in enumerate(x0):I[i]=x
        I=np.clip(I,lo+1e-9,hi-1e-9);R=differential_evolution(s.chi,s.bd,init=I,maxiter=gens,tol=1e-6,seed=seed,polish=False,mutation=(.4,.9),recombination=.8)
        return s.polish(R.x)
    def polish(s,x,n=2):
        lo=np.array([b[0] for b in s.bd]);hi=np.array([b[1] for b in s.bd]);f=lambda q:s.chi(q) if ((q>=lo)&(q<=hi)).all() else 1e9;b=f(x)
        for _ in range(n):
            z=[x]
            for i in range(s.k):
                y=x.copy();y[i]+=.03*(hi-lo)[i]*(1 if x[i]<(lo+hi)[i]/2 else -1)*(.3 if i<6 else 1);z.append(y)
            r=minimize(f,x,method='Nelder-Mead',options=dict(initial_simplex=np.array(z),maxiter=250*s.k,maxfev=250*s.k,xatol=1e-5,fatol=1e-2,adaptive=True))
            if r.fun<b:x,b=r.x,r.fun
        return x,b

    def level2(s,x,rounds=4,grid=None,verbose=False):
        """one free number per lap (height of the structure, or its strength for the tail), then the shape again"""
        n=len(s.laps);tl=s.parts[-1] in('d','d2','e2');step=np.array([-1.2,-.6,-.3,-.12,-.04,.04,.12,.3,.6,1.2])*(1. if tl else 5.);b=s.chi(x);act=[i for i in range(n) if (s.use&(s.li==i)&s.infade()).sum()>=3]
        for r in range(rounds):
            b0=b
            for sw in range(3):
                for i in act:
                    for d in step/(1+sw):
                        o=s.off.copy();o[i]+=d;c=s.chi(x,off=o)
                        if c<b-1e-3:b=c;s.off=o
            x,b=s.polish(x,n=1)
            if verbose:print(r,round(b,1),flush=True)
            if b0-b<1:break
        s.nact=len(act);return x,b
