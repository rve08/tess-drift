"""old and new eclipse clocks in one system: Gaia's light curve shape, seconds late against one steady beat"""
import sys;sys.path.insert(0,'/home/claude/rv/nh')
from t4 import *
W2='/home/claude/rv/w2/';ST=json.load(open(W2+'stars.json'));SB={s['tic']:s for s in ST}
import t3
def orbit(r):
    p=r['p'];return (p[0]*1000,*p[1:4])
def cloud(r,n=200,wide=2.,seed=3):
    """neighbours of the orbit: (ln P, e, w, M0) differences, drawn from its own errors made twice as wide"""
    C=np.array(r['cov'])[:4,:4];w,v=np.linalg.eigh(C);D_=(v*np.sqrt(np.clip(w,0,None)))@np.random.default_rng(seed).standard_normal((4,n))*wide
    P=np.maximum(r['p'][0]+D_[0],.15*r['p'][0]+.02);dl=np.log(P/r['p'][0]);dl=np.clip(dl,-.7,.7);return np.r_[np.zeros((1,4)),np.c_[dl,np.clip(D_[1],-.4,.4),D_[2],D_[3]]]
def members(q,cl): return q[0]*np.exp(cl[:,0]),np.clip(q[1]+cl[:,1],0,.95),q[2]+cl[:,2],q[3]+cl[:,3]
def light(s):
    if s['role']=='check': z=np.load(sl.G+f"cache/slide/{s['gaia']}.npz")['a'];return z[0],z[5]
    r=[(float(x['g_obs_time']),float(x['g_mag'])) for x in rd(s['gaia'],KI[1]) if x['g_mag'] and x['g_obs_time']];return np.array(sorted(r)).T
def template(s,q,size,A=None):
    """Gaia light curve with the orbit's wave taken out: beat, zero point, harmonics"""
    t,m=light(s);k=np.isfinite(m);t,m=t[k],m[k]-np.median(m[k]);t0=t.mean();x=t-t0;P=s['P'];T=np.ptp(t);V=shape(t,*q)[1];f=1/P+np.arange(-1.5,1.5001,.02)/T
    AA=np.array([A/86400]) if A is not None else -np.exp(np.linspace(np.log(.2),np.log(5),61))*size/86400
    sg=.01;w=np.ones(len(x))/sg**2;H=4
    for it in range(5):
        b=(1e99,)
        for h in(2,3,4,5,6,8):
            if 2*h+4>len(x)/3: continue
            o,fb=scan(x,m,w,V,f,AA,h);c=o.min();v=len(x)*np.log(max(c,1e-9)/len(x))+(2*h+3)*np.log(len(x))
            if v<b[0]: b=(v,h,fb[int(np.argmin(o))],AA[int(np.argmin(o))])
        H,fb,Ab=b[1:];h=np.arange(1,H+1);ph=tau*fb*(x-Ab*V);X=np.c_[np.ones(len(x)),np.cos(ph[:,None]*h),np.sin(ph[:,None]*h)];c=np.linalg.lstsq(X*np.sqrt(w)[:,None],m*np.sqrt(w),rcond=None)[0];r=m-X@c;sg=max(.0015,1.4826*np.median(abs(r-np.median(r)))*np.sqrt(len(x)/max(1,len(x)-2*H-3)));w=1/sg**2/(1+(r/sg/3)**2)
    return dict(t0=t0,f=fb,H=H,c=c,A=Ab*86400,t=t,m=m,sg=sg,w=w)
def tpl(T,ph):
    h=np.arange(1,T['H']+1);z=ph[...,None]*h;return np.cos(z)@T['c'][1:T['H']+1]+np.sin(z)@T['c'][T['H']+1:]
def dtpl(T,ph):
    h=np.arange(1,T['H']+1);z=ph[...,None]*h;return (-np.sin(z)*h)@T['c'][1:T['H']+1]+(np.cos(z)*h)@T['c'][T['H']+1:]
def read3(s):
    R=[];use=False
    for l in open(W2+f"a3/{s['tic']}.txt"):
        if l.startswith('#dataset'): ds=l.split(';')[1].split()[1];use=False
        elif l.startswith('#ra='): ra0=float(l.split()[1])*15
        elif l.startswith('#dec='): de0=float(l.split()[1]);use=3600*np.hypot((ra0-s['ra'])*np.cos(np.radians(s['dec'])),de0-s['dec'])<20
        elif l[0]!='#' and use:
            w=l.split()
            if len(w)>=13 and w[11] in 'AB': R.append((float(w[0])+2450000,ds,*map(float,w[1:6])))
    t=np.array([r[0] for r in R]);fl=np.array([r[1] for r in R]);m=np.array([r[2:] for r in R]);best=None
    for ap in range(5):
        x=m[:,ap].copy();x[x>29]=np.nan;q=[]
        for f in np.unique(fl):
            i=fl==f
            if i.sum()>=8: x[i]-=np.nanmedian(x[i])
            else: x[i]=np.nan
        sc=1.4826*np.nanmedian(abs(x))
        if best is None or sc<best[0]: best=(sc,ap,x)
    k=np.isfinite(best[2])&(abs(best[2])<1.);return t[k]-2455197.5+79/86400,best[2][k],fl[k],best[1]
def readsn(s):
    p=W2+f"sn/{s['tic']}.csv"
    rows=[r for r in csv.DictReader(l for l in open(p) if not l.startswith('#')) if r['quality']=='0' and r['detected']=='1' and r['mag_err'] and 0<float(r['mag_err'])<.08]
    t=np.array([float(r['bjd']) for r in rows])-2455197.5+18/86400;m=np.array([float(r['mag']) for r in rows]);c=np.array([r['band']+r['camera'] for r in rows]);keep=np.zeros(len(t),bool)
    for x in np.unique(c):
        i=c==x
        if i.sum()>=40: m[i]-=np.median(m[i]);keep|=i
    keep&=abs(m)<1.;return t[keep],m[keep],c[keep]
def pieces(T,t,m,g_,width=100.,need=12,extra=60.):
    """one time per piece. The shape is Gaia's, its size per band and the zero points are free"""
    P=1/T['f'];cs=np.unique(g_);Z=(g_[:,None]==cs)*1.;band=np.array([x[0] if x[0] in 'Vg' and len(x)>1 and not x[0].isdigit() and x[1]=='b' else '' for x in g_]);bs=np.unique(band);t0=t.min();ci=np.floor((t-t0)/width).astype(int);ids=[i for i in np.unique(ci) if (ci==i).sum()>=need];ph0=tau*T['f']*(t-T['t0'])
    Y=np.linspace(-.5,.5,201)[:-1]*P;best=None;tm=t.mean();T_=np.ptp(t)
    w=np.ones(len(t))
    # start: steady beat with a small slope, whole curve
    for sl_ in np.arange(-1.5,1.51,.1)*P/T_:
        for y0 in Y[::4]:
            B=tpl(T,ph0-tau*T['f']*(y0+sl_*(t-tm)));X=np.c_[Z,*[B*(band==b) for b in bs]];c,_,_,_=np.linalg.lstsq(X,m,rcond=None)
            if min(c[len(cs):])<=0: continue
            r=m-X@c;q=np.sum(np.minimum(r*r,(3*np.median(abs(r))*1.5)**2))
            if best is None or q<best[0]: best=(q,y0,sl_)
    _,y0,s0=best;late=y0+s0*(t-tm);sh={i:0. for i in ids}
    for it in range(14):
        ph=ph0-tau*T['f']*late;B=tpl(T,ph);X=np.c_[Z,*[B*(band==b) for b in bs]];c=np.linalg.lstsq(X*np.sqrt(w)[:,None],m*np.sqrt(w),rcond=None)[0];r=m-X@c;sg=np.empty(len(t))
        for x in cs: i=g_==x;sg[i]=max(.004,1.4826*np.median(abs(r[i]-np.median(r[i]))))
        w=1/sg**2/(1+(r/sg/3)**2);amp=sum(c[len(cs)+k]*(band==b) for k,b in enumerate(bs));d=-amp*dtpl(T,ph)*tau*T['f']   # mag per day of lateness
        for i in ids:
            j=ci==i;a=np.sum(w[j]*d[j]**2);dy=np.clip(np.sum(w[j]*d[j]*r[j])/a,-.03*P,.03*P);sh[i]+=dy;late[j]+=dy
    out=[]
    for i in ids:
        j=ci==i;a=w[j]*d[j]**2;e=1/np.sqrt(a.sum());bl=np.unique(np.floor(t[j]/5),return_inverse=True)[1];v=np.bincount(bl,(w[j]*d[j]*r[j]))
        if bl.max()>=4: e=max(e,np.sqrt(np.sum(v**2))/a.sum())
        out.append((np.average(t[j],weights=a),np.average(late[j]),e,j.sum()))
    o=np.array(out);o[:,1]*=86400;o[:,2]=np.hypot(o[:,2]*86400,extra);o=o[o[:,2]<P*86400/12];return o,dict(scale=[float(x) for x in c[len(cs):]],bands=bs.tolist(),n=len(t),sig=float(np.median(sg)))
def Vs(t,P,e,w,M):
    """light-time shape for many orbits at once, reference 2600"""
    M_=tau*(t[None]-2600)/P[:,None]+M[:,None];e=e[:,None];E=M_+e*np.sin(M_)
    for _ in range(12): E-=(E-e*np.sin(E)-M_)/(1-e*np.cos(E))
    return (np.cos(E)-e)*np.sin(w)[:,None]+np.sqrt(1-e*e)*np.sin(E)*np.cos(w)[:,None]
def linfit(B,y,e,V,lo,hi):
    """chi2 with the base alone; best allowed size and chi2 with the wave, for many waves"""
    w=1/e;Q=np.linalg.qr(B*w[:,None])[0];z=y*w;z=z-Q@(Q.T@z);U=V*w;U=U-(U@Q)@Q.T;n=np.maximum(np.sum(U*U,1),1e-12);a=U@z/n;c0=z@z;b=np.clip(a,lo,hi);return c0,a,1/np.sqrt(n),b,c0-a*a*n+(b-a)**2*n
def base(t,quad=True,flag=None):
    x=(t-2600)/1000;c=[np.ones(len(t)),x]+([x*x] if quad else [])
    return np.stack(c+([flag] if flag is not None and flag.any() and not flag.all() else []),1)
from scipy.stats import chi2 as CH
def inv(n,rng): return np.stack([np.log(300)+rng.random(n)*(np.log(12000)-np.log(300)),rng.random(n)*.8,rng.random(n)*tau,rng.random(n)*tau],1)
def alone(Y,q,cl,S_,n=2000,seed=21):
    """test 1: this telescope only. S_ = expected direction and size of the wave (s) if both weigh the same"""
    t,y,e=Y[:,0],Y[:,1],Y[:,2];B=base(t);lo,hi=sorted((.2*S_,5*S_));f=lambda q_:linfit(B,y,e,Vs(t,*members(q_,cl)),lo,hi)
    c0,a,sa,b,c1=f(q);i=int(np.argmin(c1));rng=np.random.default_rng(seed);R=[]
    for o in inv(n,rng):
        R.append(f((np.exp(o[0]),*o[1:]))[4].min())
    return dict(pieces=len(t),span=[float(t.min()),float(t.max())],nowave=float(c0),wave=float(c1[i]),gain=float(c0-c1[i]),A=float(a[i]),sA=float(sa[i]),A0=float(a[0]),sA0=float(sa[0]),gain0=float(c0-c1[0]),better=float(np.mean(np.array(R)<=c1[i])),gof=float(CH.sf(c1[i],len(t)-4)))
def fixed(Y,q,cl,A):
    """fit with the modern size, best and typical neighbour, against no wave; and the gain to expect if it is right"""
    t,y,e=Y[:,0],Y[:,1],Y[:,2];B=base(t);w=1/e;Q=np.linalg.qr(B*w[:,None])[0];z=y*w;z=z-Q@(Q.T@z);U=Vs(t,*members(q,cl))*w;U=U-(U@Q)@Q.T;c=np.sum((z-A*U)**2,1);return dict(fix=float(c.min()),fix_typ=float(np.median(c)),nowave=float(z@z),expect=float(np.median(A*A*np.sum(U*U,1))),expect0=float(A*A*np.sum(U[0]**2)))
def region(M_,q,A,cmax,n=2000,seed=5):
    """invented orbits that fit the modern clock as well as ours: random walk of many walkers inside chi2 <= cmax, started everywhere"""
    t,y,e,fl=M_;B=base(t,True,fl);rng=np.random.default_rng(seed);S_=A;lo,hi=sorted((.1*S_,10*S_));f=lambda o:linfit(B,y,e,Vs(t,np.exp(o[:,0]),o[:,1],o[:,2],o[:,3]),lo,hi)[4]
    X=inv(300000,rng);c=np.concatenate([f(X[i:i+20000]) for i in range(0,len(X),20000)]);k=np.argsort(c)[:400];X,c=X[k],c[k]
    # go down first, then wander inside
    def wander(X,c,steps,keep=False):
        out=[]
        for s in range(steps):
            i=rng.permutation(len(X));h=len(X)//2
            for a,b in((i[:h],i[h:]),(i[h:],i[:h])):
                p,r=X[b[rng.integers(0,len(b),len(a))]],X[b[rng.integers(0,len(b),len(a))]];N=X[a]+(2.38/np.sqrt(8)*rng.choice([1.,.3,.05],len(a)))[:,None]*(p-r)+rng.standard_normal((len(a),4))*np.array([1e-3,1e-3,3e-3,3e-3])
                ok=(N[:,0]>np.log(300))&(N[:,0]<np.log(12000))&(N[:,1]>=0)&(N[:,1]<=.8);cn=np.full(len(a),1e99)
                if ok.any(): cn[ok]=f(N[ok])
                lim=np.maximum(c[a],cmax);g_=cn<=lim;X[a[g_]]=N[g_];c[a[g_]]=cn[g_]
            if keep and s%20==19: j=c<=cmax;out.append(X[j].copy())
        return X,c,out
    X,c,_=wander(X,c,1500);inside=float(np.mean(c<=cmax));X,c,o=wander(X,c,1500,True);o=np.concatenate(o) if o else np.zeros((0,4))
    if len(o)>n: o=o[rng.choice(len(o),n,replace=False)]
    return o,inside
def both(M_,Y,q,cl,A,half,n=2000):
    """test 2: modern clock and old clock in one line"""
    t,y,e,fl=M_;lo,hi=sorted((.1*A,10*A));Bm=base(t,True,fl);cm=linfit(Bm,y,e,Vs(t,*members(q,cl)),lo,hi);ref=cm[4].min();cmax=ref+9
    ta=np.r_[t,Y[:,0]];ea=np.r_[e,Y[:,2]];fa=np.r_[fl,0*Y[:,0]];Ba=base(ta,True,fa);KK=range(-3,4)
    def joint(P,e_,w,M0):
        V=Vs(ta,P,e_,w,M0);c=None
        for k in KK:
            x=linfit(Ba,np.r_[y,Y[:,1]+k*half],ea,V,lo,hi)[4];c=x if c is None else np.minimum(c,x)
        return c
    ok=cm[4]<=cmax;mem=members(q,cl);J=joint(*[m[ok] for m in mem]);price=float(J.min()-ref);O,ins=region(M_,q,A,cmax,n)
    r=dict(modern=float(ref),n_modern=len(t),price=price,n_old=len(Y),gof=float(CH.sf(price,len(Y))),members=int(ok.sum()),price_typ=float(np.median(J)-ref),inside=ins,n_inv=len(O))
    if len(O): c=joint(np.exp(O[:,0]),O[:,1],O[:,2],O[:,3])-ref;r.update(cheaper=float(np.mean(c<=price)),inv_med=float(np.median(c)),inv_lap=np.percentile(np.exp(O[:,0]),[5,50,95]).tolist());j=c<=np.percentile(c,5);r['best_lap']=np.percentile(np.exp(O[j,0]),[5,50,95]).tolist()
    return r
def star(s,R,which='a3',width=100.):
    r=R[s['tic']];q=orbit(r);cl=cloud(r);size=r['K']*q[0]*86400/tau/299792.458;S_=-size;A=r.get('A');A=A if A is not None and A*S_>0 else None
    T=template(s,q,size,A);Am=A if A is not None else T['A'];t,m,g_=(read3(s)[:3] if which=='a3' else readsn(s));o=dict(tic=s['tic'],verdict=s['verdict'],role=s['role'],kind=r['kind'],n=len(t),scatter=float(1.4826*np.median(abs(m))),lap=q[0],A=float(Am),size=float(S_),P=1/T['f'])
    if len(t)<60: o['why']='too few points';return o
    Y,i=pieces(T,t,m,g_,width);o.update(i=i,Y=Y.tolist())
    if len(Y)<7: o['why']='too few pieces';return o
    o['alone']=alone(Y,q,cl,S_);o['fixed']=fixed(Y,q,cl,Am)
    # modern clock in the same system: Gaia with the same shape, TESS from the saved clock with its own offset
    gt,gm=T['t'],T['m'];G,_=pieces(T,gt,gm,np.array(['G']*len(gt)),250.,5,10.);se=r.get('se',30.);M_=[G[:,0],G[:,1],np.hypot(G[:,2],se),0*G[:,0]]
    if r['kind']=='joint':
        c={k:np.array(v) for k,v in r['c'].items()};j=c['tess']==1
        if j.any(): sh=(c['t'][j]-2600)*(r['beat']/ (1/T['f'])-1)*86400;M_=[np.r_[M_[0],c['t'][j]],np.r_[M_[1],c['y'][j]+sh],np.r_[M_[2],np.hypot(c['e'][j],se)],np.r_[M_[3],np.ones(j.sum())]]
    o['M']=[x.tolist() for x in M_]
    if which=='a3' and len(M_[0])>=7:
        o['both']=both(M_,Y,q,cl,Am,43200/T['f'])
    return o
def both2(M_,Y,q,cl,A,half,n=300):
    """test 2 repaired: every invented orbit gets the same cloud of neighbours as ours, all inside the same modern limit"""
    t,y,e,fl=M_;lo,hi=sorted((.1*A,10*A));Bm=base(t,True,fl);md=lambda q_:linfit(Bm,y,e,Vs(t,*members(q_,cl)),lo,hi)[4];cm=md(q);ref=cm.min();cmax=ref+9
    ta=np.r_[t,Y[:,0]];ea=np.r_[e,Y[:,2]];fa=np.r_[fl,0*Y[:,0]];Ba=base(ta,True,fa)
    def joint(q_,ok):
        V=Vs(ta,*[m[ok] for m in members(q_,cl)]);return min(linfit(Ba,np.r_[y,Y[:,1]+k*half],ea,V,lo,hi)[4].min() for k in range(-3,4))
    J=joint(q,cm<=cmax);O,ins=region(M_,q,A,cmax,n);c=[]
    for o in O: q_=(np.exp(o[0]),*o[1:]);ok=md(q_)<=cmax;ok[0]=True;c.append(joint(q_,ok))
    c=np.array(c);return dict(price=float(J-ref),n_old=len(Y),gof=float(CH.sf(J-ref,len(Y))),cheaper=float(np.mean(c<=J)),n_inv=len(c),inv_med=float(np.median(c)-ref),lap=np.percentile(np.exp(O[:,0]),[5,50,95]).tolist())
def full(sets,q,A,quad=True,wave=True,starts=None):
    """all clocks in one line: sets = list of (t,y,e,flag); the old one may be moved by half laps (already done). Orbit free"""
    from scipy.optimize import least_squares
    t,y,e,fl=[np.concatenate(x) for x in zip(*sets)];B=base(t,quad,fl)
    if not wave:
        w=1/e;c=np.linalg.lstsq(B*w[:,None],y*w,rcond=None)[0];r=(y-B@c)*w;return dict(chi2=float(r@r),n=len(t),k=B.shape[1],r=r)
    w=1/e;Q=np.linalg.qr(B*w[:,None])[0];z=y*w;z=z-Q@(Q.T@z)
    def res(p):
        v=Vs(t,np.array([np.exp(p[0])]),np.array([p[1]]),np.array([p[2]]),np.array([p[3]]))[0]*w;v=v-Q@(Q.T@v);a=(v@z)/max(v@v,1e-9);return z-a*v
    best=None
    for s in (starts or [(np.log(q[0]*f),q[1],q[2],q[3]) for f in(.8,.9,.95,1,1.05,1.12,1.25)]):
        try: r=least_squares(res,s,bounds=([np.log(150),0,-20,-20],[np.log(60000),.95,20,20]),x_scale=[.02,.1,.3,.3])
        except Exception: continue
        if best is None or r.cost<best.cost: best=r
    p=best.x;C=np.linalg.pinv(best.jac.T@best.jac);v=Vs(t,np.array([np.exp(p[0])]),np.array([p[1]]),np.array([p[2]]),np.array([p[3]]))[0];X=np.c_[B,v];c=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0];Cl=np.linalg.pinv((X*w[:,None]).T@(X*w[:,None]))
    return dict(chi2=float(2*best.cost),n=len(t),k=B.shape[1]+5,P=float(np.exp(p[0])),sP=float(np.exp(p[0])*np.sqrt(C[0,0])),e=float(p[1]),se=float(np.sqrt(C[1,1])),w=float(p[2]),M0=float(p[3]),A=float(c[-1]),sA=float(np.sqrt(Cl[-1,-1])),c2=float(c[2]) if quad else 0.,sc2=float(np.sqrt(Cl[2,2])) if quad else 0.,coef=c.tolist(),r=2*0+(y-X@c)*w)
