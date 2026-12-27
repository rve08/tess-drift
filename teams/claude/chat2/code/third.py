# close pair + hidden third star: Gaia speeds, ASAS-SN, TESS times (claude2; same method as for TIC 155168028)
import numpy as np,csv,glob,warnings;warnings.filterwarnings('ignore')
from scipy.optimize import least_squares
C=299792.458
def kep(t,P,e,tp):
    M=(2*np.pi*(t-tp)/P)%(2*np.pi);E=M+e*np.sin(M)
    for _ in range(25): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
def dl(t,P,h,k,tp): e=np.hypot(h,k);w=np.arctan2(k,h);f=kep(t,P,e,tp);return (1-e*e)/(1+e*np.cos(f))*np.sin(f+w)   # delay for a sin i = 1
def vel(t,P,h,k,tp): e=np.hypot(h,k);w=np.arctan2(k,h);f=kep(t,P,e,tp);return np.cos(f+w)+e*np.cos(w)
def asini(K,P,e): return K*P*86400*np.sqrt(1-e*e)/(2*np.pi)/C   # light seconds
def rv(f):
    R=[x for x in csv.DictReader(open(f)) if x['rv_validity_flag'].lower()=='true' and x['radial_velocity'] not in('','NaN')];return np.array(sorted((float(x['obs_time_rv'])-1802.5,float(x['radial_velocity']),float(x['radial_velocity_error'])) for x in R)).T
def scan(t,y,s,fr,ph=None):   # share of scatter explained by every lap; pair's own swing (ph) taken out with it
    W=1/s**2;W=W/W.sum();N=[np.ones(len(t))]+([g(2*np.pi*j*ph) for j in(1,2) for g in(np.cos,np.sin)] if ph is not None else []);N=np.array(N).T;sw=np.sqrt(W)[:,None];Q,_=np.linalg.qr(N*sw);y0=y*sw[:,0];y0=y0-Q@(Q.T@y0);a=2*np.pi*np.outer(fr,t);c=np.cos(a)*sw.T;d=np.sin(a)*sw.T;c-=(c@Q)@Q.T;d-=(d@Q)@Q.T
    cc=(c*c).sum(1);dd=(d*d).sum(1);cd=(c*d).sum(1);yc=c@y0;yd=d@y0;return (dd*yc**2+cc*yd**2-2*cd*yc*yd)/(cc*dd-cd**2)/(y0@y0)
class AS:
    def __init__(S,f,P0,NH=6,lim=.6):
        R=[x for x in csv.DictReader(l for l in open(f) if l[0]!='#') if x['detected']=='1' and x['mag'] and (int(x['quality'])&0x617)==0]
        t=np.array([float(x['bjd']) for x in R])-2457000;m=np.array([float(x['mag']) for x in R]);cam=np.array([x['band']+x['camera'] for x in R]);med={c:np.median(m[cam==c]) for c in set(cam)};k=np.array([abs(a-med[c])<lim for a,c in zip(m,cam)])&np.array([(cam==c).sum()>40 for c in cam]);o=np.argsort(t[k]);S.t,S.m,S.cam=t[k][o],m[k][o],cam[k][o];S.NH=NH;S.P=P0;S.setz()
        g=P0+np.arange(-6e-5,6.05e-5,1e-6)*P0/.46;z=[(S.res(0*S.t,P=p)**2).sum() for p in g];i=int(np.argmin(z));S.P=g[i];S.edge=i in(0,len(g)-1)
        for _ in range(4): r=S.res(0*S.t);sd=1.48*np.median(abs(r));S.t,S.m,S.cam=[x[abs(r)<4*sd] for x in(S.t,S.m,S.cam)];S.setz()
        S.sd=S.res(0*S.t).std()
    def setz(S):
        S.b=np.array([c[0] for c in S.cam]);yr=np.floor((S.t-60)/365.25).astype(int);S.Z=np.array([((S.cam==c)&(yr==y))*1. for c in sorted(set(S.cam)) for y in np.unique(yr[S.cam==c])]).T;S.bs=sorted(set(S.b))
    def X(S,d,P=None):
        ph=(S.t-2840-d)/(P or S.P);return np.c_[np.array([g(2*np.pi*j*ph)*(S.b==b) for b in S.bs for j in range(1,S.NH+1) for g in(np.cos,np.sin)]).T,S.Z]
    def res(S,d,P=None): X=S.X(d,P);return S.m-X@np.linalg.lstsq(X,S.m,rcond=None)[0]
    def fit(S,D,quad=True,size=True):   # shift = c0 + c1 t + c2 t^2 + size*D
        u=np.zeros(4);st=np.array([3e-4,3e-4,3e-4,.03]);ix=[1]+[2]*quad+[3]*size;f=lambda u:S.res(u[0]+u[1]*(S.t-2840)/1000+u[2]*((S.t-2500)/1000)**2+u[3]*D)/S.sd
        for _ in range(10):
            r=f(u);J=np.array([(f(u+np.eye(4)[i]*st[i])-f(u-np.eye(4)[i]*st[i]))/2/st[i] for i in ix]).T;d=-np.linalg.lstsq(J,r,rcond=None)[0];u[ix]+=d
            if (abs(d)<.01*st[ix]).all(): break
        r=f(u);n=len(r)-S.X(0*S.t).shape[1]-len(ix);sc=(r@r/n)**.5;e=np.zeros(4);e[ix]=np.sqrt(np.diag(np.linalg.pinv(J.T@J)))*sc;return r@r,u,e
    def lap(S,laps,nshuf=20,rng=None):   # free search, nothing but this light
        c,u,_=S.fit(0*S.t,True,False);d=u[0]+u[1]*(S.t-2840)/1000+u[2]*((S.t-2500)/1000)**2;r=S.res(d)/S.sd;h=2e-4;X=S.X(d);c=np.linalg.lstsq(X,S.m,rcond=None)[0];nb=2*S.NH*len(S.bs);g=-(S.X(d+h)[:,:nb]@c[:nb]-S.X(d-h)[:,:nb]@c[:nb])/2/h/S.sd
        Q,_=np.linalg.qr(np.c_[X,g,g*S.t/1000,g*(S.t/1000)**2]);r=r-Q@(Q.T@r)
        def pw(rr):
            o=[]
            for P in laps: B=np.c_[g*np.cos(2*np.pi*S.t/P),g*np.sin(2*np.pi*S.t/P)]*1e-3;B=B-Q@(Q.T@B);q=np.linalg.lstsq(B,rr,rcond=None)[0];o.append((rr@rr-((rr-B@q)**2).sum(),np.hypot(*q)*86.4))
            return np.array(o)
        o=pw(r);rng=rng or np.random.default_rng(1);sh=[pw((lambda y:y-Q@(Q.T@y))(rng.permutation(r)))[:,0].max() for _ in range(nshuf)];return o,sh
def tess(files,P,NH=10):
    from astropy.io import fits
    seg=[]
    for f in sorted(files):
        s=int(f.split('/s')[-1][:4]);h=fits.open(f);d=h[1].data;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);q=np.array(d['QUALITY']);q=q&~4096 if 'QLP' in f else q;k=np.isfinite(t+y)&(q==0);t,y=t[k],y[k]/np.median(y[k]);ex=int(f.split('_')[-1][:-5])
        b=np.floor(t/P).astype(int);u=np.unique(b);g=[(t[b==i].mean(),y[b==i].mean()) for i in u if (b==i).sum()>.9*P*86400/ex];g=np.array(g);y=y/np.interp(t,g[:,0],g[:,1]);m=np.median(t)
        for hh,kk in((0,t<m),(1,t>=m)): seg.append((s,hh,t[kk],y[kk],ex))
    def H(ph,ex): return np.array([np.ones(len(ph))]+[g(2*np.pi*j*ph)*np.sinc(j*ex/86400/P) for j in range(1,NH+1) for g in(np.cos,np.sin)]).T
    T0=2840.
    def tm(sh,use):
        A=np.concatenate([H((seg[i][2]-T0-sh[i])/P,seg[i][4]) for i in use]);B=np.concatenate([seg[i][3] for i in use]);c=np.linalg.lstsq(A,B,rcond=None)[0];r=B-A@c;k=abs(r)<5*1.48*np.median(abs(r));return np.linalg.lstsq(A[k],B[k],rcond=None)[0]
    def one(i,c,x0,cc=None):
        _,_,t,y,ex=seg[i];w=np.ones(len(t),bool) if cc is None else abs(((t-T0-x0)/P-cc+.5)%1-.5)<.14
        def f(p): m=H((t-T0-p[0])/P,ex)@c;a=np.c_[np.ones(len(t)),m-1,t-t.mean()][w];return y[w]-a@np.linalg.lstsq(a,y[w],rcond=None)[0]
        b=min((least_squares(f,[x0+d],x_scale=[.002],loss='soft_l1',f_scale=.01) for d in((-.03,0,.03) if cc is None else(0,))),key=lambda r:r.cost);r=f(b.x);J=(f(b.x+1e-4)-f(b.x-1e-4))/2e-4;return b.x[0],r.std()/np.sqrt(J@J),r.std()
    n=len(seg);ref=[i for i in range(n) if seg[i][4]==min(q[4] for q in seg)][:4] or [0];sh=np.zeros(n);c=tm(sh,ref[:1])
    for it in range(4):
        o=[one(i,c,sh[i]) for i in range(n)];sh=np.array([x[0] for x in o])
        if it<3: c=tm(sh,range(n))
    ph=np.linspace(0,1,4001);m=H(ph,0)@c;i1=m.argmin();i2=np.where(abs((ph-ph[i1]+.5)%1-.5)>.25,m,9).argmin();R=[]
    for i in range(n): a=one(i,c,sh[i],ph[i1]);b=one(i,c,sh[i],ph[i2]);R.append((seg[i][0],seg[i][1],seg[i][2].mean(),sh[i],o[i][1],a[0],a[1],b[0],b[1]))
    return np.array(R),dict(T0=T0,P=P,p1=ph[i1],p2=ph[i2],d1=1-m[i1]/m.max(),d2=1-m[i2]/m.max(),c=c,H=H)
def stretches(A,D,days=45,nmin=40):   # delay (s) of the pair in short stretches; D = model shift (days) used to get a sharp template
    X=A.X(D);c=np.linalg.lstsq(X,A.m,rcond=None)[0];nb=2*A.NH*len(A.bs);h=2e-4;g=(A.X(D+h)[:,:nb]@c[:nb]-A.X(D-h)[:,:nb]@c[:nb])/2/h;r=A.m-X@c;o=[]
    b=np.floor(A.t/days).astype(int)
    for u in np.unique(b):
        i=b==u
        if i.sum()<nmin: continue
        cs=np.array([(A.cam[i]==q)*1. for q in sorted(set(A.cam[i]))]).T;G=np.c_[g[i],cs];q=np.linalg.lstsq(G,r[i],rcond=None)[0];z=r[i]-G@q;s=z.std()*np.sqrt(np.linalg.pinv(G.T@G)[0,0]);o.append((A.t[i].mean(),(q[0]+D[i].mean())*86400,s*86400,i.sum(),D[i].mean()*86400))
    return np.array(o)
def joint(t,v,s,ph,tt,y,e,As,p0,jit,nb=200,seed=0):   # p: P h k tp K g ps pc | a_pair c0 c1 c2 zero of TESS against ASAS
    def mod(p,wv,wt,wa):
        P,h,k,tp,K,g,ps,pc,a,c0,c1,c2,z=p;f=lambda x:c0+c1*(x-2840)/1000+c2*((x-2500)/1000)**2-a*dl(x,P,h,k,tp)
        r=(v-g-K*vel(t,P,h,k,tp)-ps*np.sin(2*np.pi*ph)-pc*np.cos(2*np.pi*ph))/np.hypot(s,jit);r=np.sign(r)*np.sqrt(4.5*(np.sqrt(1+r*r/2.25)-1))
        return np.r_[wv*r,wt*(y-z-f(tt))/e,wa*(As[:,1]-f(As[:,0]))/As[:,2]]
    xs=np.array([1,.02,.02,5,1,1,1,1,10,20,20,20,20.]);big=1e5;lo=np.array([p0[0]*.8,-.6,-.6,p0[3]-p0[0],0]+[-300]*3+[0]+[-big]*4);hi=np.array([p0[0]*1.25,.6,.6,p0[3]+p0[0],200]+[300]*3+[3000]+[big]*4);go=lambda x0,*w:least_squares(lambda p:mod(p,*w),x0,x_scale=xs,bounds=(lo,hi),max_nfev=80).x
    one=[np.ones(len(x)) for x in(t,tt,As)];p=go(p0,*one);r=mod(p,*one);rng=np.random.default_rng(seed);B=[go(p,*[np.sqrt(rng.exponential(1,len(x))) for x in(t,tt,As)]) for _ in range(nb)]
    n1,n2=len(t),len(tt);return p,np.array(B),((r[:n1]**2).sum(),(r[n1:n1+n2]**2).sum(),(r[n1+n2:]**2).sum())
def derive(p): e=np.hypot(p[1],p[2]);a3=asini(p[4],p[0],e);tot=(a3+p[8])/499.0048;M=tot**3/(p[0]/365.25)**2;q=p[8]/a3;return np.array([p[0],e,np.degrees(np.arctan2(p[2],p[1])),p[4],p[8],a3,q,M,M/(1+q),M*q/(1+q)])
class Pos:
    def __init__(S,fa,fp):
        import sys;sys.path.insert(0,'/home/claude/rv/et');import posfit
        R=[]
        for r in csv.DictReader(open(fp)):
            try:R.append((float(r['g_obs_time'])-1802.5,float(r['g_flux'])))
            except ValueError: pass
        R=np.array(sorted(R));X=[]
        for v in posfit.load(fa):
            j=abs(R[:,0]-v[0]).argmin()
            if abs(R[j,0]-v[0])<.02: X.append((*v[:5],R[j,1]))
        S.t,S.psi,S.pf,S.w,S.pe,F=np.array(X).T;S.F=F/F.mean();S.s,S.c=np.sin(S.psi),np.cos(S.psi);S.yr=(S.t-1200)/365.25;S.n=len(S.t)
    def base(S,nb): return np.array([S.s,S.c]+[S.yr**k*f for k in range(1,nb+1) for f in(S.s,S.c)]).T
    def xz(S,P,e,tp):
        M=(2*np.pi*(S.t-tp)/P)%(2*np.pi);E=M+e*np.sin(M)
        for _ in range(20): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
        return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)
    def free(S,o,nb,g=None):   # nested linear fits: none / steady / slide / both; returns rms and the slide's Thiele-Innes elements
        x,z=S.xz(o[0],np.hypot(o[1],o[2]),o[3]);T=np.array([x*S.c,x*S.s,z*S.c,z*S.s]).T;g=1/S.F-1 if g is None else g;B=np.c_[S.base(nb),S.pf];out=[]
        for X in(B,np.c_[B,T],np.c_[B,T*g[:,None]],np.c_[B,T,T*g[:,None]]): q=np.linalg.lstsq(X,S.w,rcond=None)[0];r=S.w-X@q;out.append((r@r,X.shape[1]))
        return out,q[-4:],q[-8:-4]
    def tied(S,o,asi,r,q,nb,wt=1.,full=False):   # asi = separation x sin i (AU), r = M3/Mpair, q = cos i, node, light share of third star
        ci,N,L=q;x,z=S.xz(o[0],np.hypot(o[1],o[2]),o[3]);w=np.arctan2(o[2],o[1]);u=x*np.cos(w)-z*np.sin(w);v=x*np.sin(w)+z*np.cos(w);no=u*np.cos(N)-v*ci*np.sin(N);ea=u*np.sin(N)+v*ci*np.cos(N)
        off=(L/S.F-r/(1+r))*(no*S.c+ea*S.s)*asi/np.sqrt(1-ci*ci);X=np.c_[S.base(nb),S.pf+off]*(wt if np.isscalar(wt) else wt[:,None]);k=np.linalg.lstsq(X,S.w*wt,rcond=None)[0];rr=S.w*wt-X@k;return (rr,k) if full else rr
    def best(S,o,asi,r,nb,wt=1.,st=None):
        b=None
        for ci in((-.6,-.2,.2,.6) if st is None else(0,)):
            for N in(np.arange(0,2*np.pi,np.pi/3) if st is None else(0,)):
                z=least_squares(lambda q:S.tied(o,asi,r,q,nb,wt),[ci,N,.38] if st is None else st,bounds=([-.995,-9,0],[.995,16,1]),x_scale=[.1,.3,.05],max_nfev=40)
                if b is None or z.cost<b.cost:b=z
        return b
