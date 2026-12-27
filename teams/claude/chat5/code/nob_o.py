# orbit search by light travel time: TESS sector times + ASAS-SN (and Gaia) eclipse times in 90-day pieces
import os
for v in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):os.environ.setdefault(v,'1')
import sys,csv,io,pickle,numpy as np;sys.path.insert(0,'code')
from numba import njit
from nob import shape,fo
import nob_sv as sv
D=86400.
def fit_(t):return pickle.load(open(f'nob/fit/{t}.pkl','rb'))
def survey(t,extra=None):
    """list of (band, time, relative flux, error) for ASAS-SN; per camera flattened"""
    out=[];f=f'nob/as/{t}.csv'
    if not os.path.exists(f):return out
    L=[l for l in open(f) if not l.startswith('#')];R=list(csv.DictReader(L));S=fit_(t);G={}
    for r in R:
        try:
            if r['quality']!='0' or r['detected'] not in('1','True','true') or not float(r['mag_err'])>0:continue
            G.setdefault((r['band'],r['camera']),[]).append((float(r['bjd'])-2457000,float(r['mag']),float(r['mag_err'])))
        except ValueError:pass
    for (b,c),x in G.items():
        x=np.array(sorted(x))
        if len(x)<40:continue
        y=10**(-.4*(x[:,1]-np.median(x[:,1])));T=x[:,0];m=np.empty(len(y))
        for i in range(len(y)):   # running baseline: median of the upper light within 60 d
            a,z=np.searchsorted(T,[T[i]-60,T[i]+60]);q=y[a:z];m[i]=np.percentile(q,60) if len(q)>15 else np.nan
        g=np.isfinite(m);y=y/m;s=1.48*np.nanmedian(abs(y[g]-np.nanmedian(y[g])));e=np.hypot(s,.4*x[:,2]);g&=(y<1+4*s)&(e<.12);out.append((b,T[g],y[g]-1,e[g]))
    return out
def slide(S,k):
    if (k,1) not in S['E']:return 0.,0.
    m=sv.seas(S,S['E'][k,0]);d=sv.seas(S,S['E'][k,1]);j=[(a,b) for a,x in enumerate(m[:,0]) for b,y in enumerate(d[:,0]) if abs(x-y)<30]
    if not j:return 0.,0.
    a,b=np.array(j).T;df=d[b,1]-m[a,1];es=np.hypot(d[b,2],m[a,2]);x=m[a,0]-S['Tm0'];w=1/es**2;mu=(w*df).sum()/w.sum()
    if len(a)<3:return mu,0.
    A=np.c_[np.ones(len(x)),x]/es[:,None];p=np.linalg.lstsq(A,df/es,rcond=None)[0];gain=((df-mu)**2*w).sum()-((df-A*es[:,None]@p)**2*w).sum();return (p[0],p[1]) if gain>25 else (mu,0.)
def pieces(t,LC,step=90.):
    S=fit_(t);O=[[],[]];info={}
    for k in(0,1):
        P,T0=S['P'][k],S['T'][k];d=[np.nanmedian(S['E'][k,j][:,2]) for j in range(len(S['sh'][k]))]
        if not np.isfinite(d[0]):continue
        sl=slide(S,k);H=min(.23*P,.22);g=np.arange(-H,H+1e-9,min(.0025,P/400))
        def tmpl(T,x):
            z=0.
            for j,(ph,w,q) in enumerate(S['sh'][k]):
                if j and not np.isfinite(d[j]):continue
                o=0. if j==0 else (sl[0]+sl[1]*(T-S['Tm0']))/D
                z=z+d[j]*shape(fo(T,T0+x+o+ph*P,P),w,q,.001)
            return -z
        A={}
        for b in sorted({l[0] for l in LC}):
            T=np.concatenate([l[1] for l in LC if l[0]==b]);y=np.concatenate([l[2] for l in LC if l[0]==b]);e=np.concatenate([l[3] for l in LC if l[0]==b]);o=1-k;bad=np.zeros(len(T),bool)
            for ph,w,q in S['sh'][o]:bad|=abs(fo(T,S['T'][o]+ph*S['P'][o],S['P'][o]))<1.15*w+.02
            if bad.mean()<.45:T,y,e=T[~bad],y[~bad],e[~bad]
            i=np.argsort(T);T,y,e=T[i],y[i],e[i];M=np.array([tmpl(T,x) for x in g]);A[b]=(T,y,e,M)
        if not A:continue
        f={b:1. for b in A}
        for rnd in range(4):
            res=[];lo=min(a[0][0] for a in A.values());hi=max(a[0][-1] for a in A.values());acc={b:[0.,0.] for b in A};t0=lo
            while t0<hi:
                done=False
                for mult in(1,2,4):
                    c=np.zeros(len(g));n=0;tt=[];kp=[]
                    for b,(T,y,e,M) in A.items():
                        a,z=np.searchsorted(T,[t0,t0+step*mult])
                        if z-a<4:continue
                        m=M[:,a:z];w=1/e[a:z]**2;r=y[a:z]-f[b]*m;ch=np.minimum(r*r*w,20.).sum(1);c+=ch;n+=z-a;inn=(m.min(0)<-.1*d[0]);tt+=list(T[a:z][inn]);kp.append((b,a,z,w))
                    if n>8:
                        nul=0.
                        for b,a,z,w in kp:nul+=np.minimum(A[b][1][a:z]**2*w,20.).sum()
                        i=int(np.argmin(c));s2=max(c[i]/max(n-2,1),1.);nm=nul-c[i]
                        # second best minimum far away must be clearly worse
                        far=abs(g-g[i])>.5*S['sh'][k][0][1];alt=c[far].min()-c[i] if far.any() else 99
                        if nm/s2>16 and alt/s2>9 and 0<i<len(g)-1:
                            ii=np.flatnonzero(c-c[i]<4*s2);a0,z0=max(ii[0]-1,0),min(ii[-1]+2,len(g));p=np.polyfit(g[a0:z0]-g[i],c[a0:z0],2) if z0-a0>=4 else (0,0,0);er=np.sqrt(s2/p[0]) if p[0]>0 else (z0-a0)*(g[1]-g[0])/4;x=g[i]-(p[1]/2/p[0] if p[0]>0 else 0);x=x if abs(x-g[i])<2*er+.004 else g[i]
                            res.append((np.mean(tt) if tt else t0+step*mult/2,x*D,max(er*D,20.),nm/s2,mult))
                            for b,a,z,w in kp:m=A[b][3][i,a:z];acc[b][0]+=(w*m*A[b][1][a:z]).sum();acc[b][1]+=(w*m*m).sum()
                            t0+=step*mult;done=True;break
                if not done:t0+=step
            for b in A:
                if acc[b][1]>0:f[b]=float(np.clip(acc[b][0]/acc[b][1],.2,2.))
        O[k]=np.array(res).reshape(-1,5);info[k]=dict(f=f,slide=sl)
    return O,info
def data(t,O=None,add=40.):
    """rows: time, pair, delay s, error s, group(0..: constant), slide column"""
    S=fit_(t);R=[]
    for (k,j),e in S['E'].items():
        for i in range(S['n']):
            if np.isfinite(e[i,0]) and e[i,2]>4*e[i,3] and e[i,1]*D<600:R.append((S['tm'][i],k,e[i,0]*D,np.hypot(e[i,1]*D,add),2*k+j,j,0))
    if O:
        for k in(0,1):
            for r in O[k]:R.append((r[0],k,r[1],np.hypot(r[2],add),2*k,0,1))
    return np.array(R),S['Tm0']
def nuis(R,Tm,sl=(0,0)):
    x=(R[:,0]-Tm)/1000;C=[]
    for k in(0,1):
        m=R[:,1]==k
        if m.any():C.append(m*1.);C.append(m*x)
        s=m&(R[:,5]==1)
        if s.any():C.append(s*1.)
        if s.any() and sl[k]:C.append(m*(R[:,5]-.5)*x)
    return np.array(C).T
@njit(cache=True,fastmath=True)
def kep(M,e):
    M=M%(2*np.pi);E=M+e*np.sin(M)
    for _ in range(30):
        d=(E-e*np.sin(E)-M)/(1-e*np.cos(E));E-=d
        if abs(d)<1e-10:break
    return E
@njit(cache=True,fastmath=True)
def grid(t,pair,y,Q,PP,EE,nt,nw,lim):
    """y, columns are whitened; Q orthonormal basis of the nuisances (n,m). returns best chi2 per lap and its parameters"""
    n=len(t);m=Q.shape[1];out=np.zeros((len(PP),7));w=y[:,1]
    for ip in range(len(PP)):
        P=PP[ip];best=1e30;Kmax=499.005*(lim*(P/365.25)**2)**(1/3)
        for ie in range(len(EE)):
            e=EE[ie];se=np.sqrt(1-e*e);ntt=nt if e>0 else 1
            for it in range(ntt):
                a=np.zeros((2,n));b=np.zeros((2,n))
                for i in range(n):
                    E=kep(2*np.pi*(t[i]/P-it/ntt),e);cx=np.cos(E)-e;sx=se*np.sin(E);k=int(pair[i]);sg=1. if k==0 else -1.
                    a[k,i]=sg*w[i]*cx;b[k,i]=sg*w[i]*sx
                # delay = K (cx sin w + sx cos w)
                r=np.zeros((4,n))
                for q in range(4):
                    v=a[q//2] if q%2==0 else b[q//2]
                    for i in range(n):r[q,i]=v[i]
                    for j in range(m):
                        s=0.
                        for i in range(n):s+=Q[i,j]*v[i]
                        for i in range(n):r[q,i]-=s*Q[i,j]
                G=np.zeros((4,4));h=np.zeros(4)
                for q in range(4):
                    for i in range(n):h[q]+=r[q,i]*y[i,0]
                    for p in range(4):
                        for i in range(n):G[q,p]+=r[q,i]*r[p,i]
                for iw in range(nw):
                    om=2*np.pi*iw/nw;s,c=np.sin(om),np.cos(om)
                    AA=G[0,0]*s*s+2*G[0,1]*s*c+G[1,1]*c*c;BB=G[2,2]*s*s+2*G[2,3]*s*c+G[3,3]*c*c;AB=G[0,2]*s*s+(G[0,3]+G[1,2])*s*c+G[1,3]*c*c;ha=h[0]*s+h[1]*c;hb=h[2]*s+h[3]*c
                    dt=AA*BB-AB*AB
                    if dt>1e-9*AA*BB and AA>0 and BB>0:KA=(BB*ha-AB*hb)/dt;KB=(AA*hb-AB*ha)/dt
                    else:KA=0.;KB=0.
                    if KA<0 or KB<0:
                        KA1=max(ha/AA,0.) if AA>0 else 0.;KB1=max(hb/BB,0.) if BB>0 else 0.
                        if KA1*ha>KB1*hb:KA,KB=KA1,0.
                        else:KA,KB=0.,KB1
                    q=np.sqrt(1.) ;tot=KA+KB
                    if tot>Kmax:KA*=Kmax/tot;KB*=Kmax/tot
                    g=2*(KA*ha+KB*hb)-(KA*KA*AA+2*KA*KB*AB+KB*KB*BB)
                    if -g<best:best=-g;out[ip,0]=-g;out[ip,1]=P;out[ip,2]=e;out[ip,3]=it/ntt;out[ip,4]=om;out[ip,5]=KA;out[ip,6]=KB
    return out
EE=np.array([0,.15,.3,.45,.6,.72,.82])
def laps(lo=50.,hi=6000.,span=2500.):
    P=[lo]
    while P[-1]<hi:P.append(P[-1]+min(P[-1]*.01,.12*P[-1]**2/span))
    return np.array(P)
def curve(p,t,pair):
    P,e,tau,om,KA,KB=p;E=np.array([kep(2*np.pi*(x/P-tau),e) for x in t]);f=(np.cos(E)-e)*np.sin(om)+np.sqrt(1-e*e)*np.sin(E)*np.cos(om);return np.where(pair==0,KA,-KB)*f
def polish(p,R,Tm,N,lim=20.,free=True,P=None):
    from scipy.optimize import least_squares
    w=1/R[:,3];x=R[:,0]-Tm;Q,_=np.linalg.qr(N*w[:,None])
    def un(v):
        P_=np.exp(v[0]);ec,es=v[1],v[2];e=min(np.hypot(ec,es),.9);return P_,e,v[3],np.arctan2(es,ec),v[4]*1000,v[5]*1000
    def r(v):
        q=un(v);z=(R[:,2]-curve(q,x,R[:,1]))*w;z=z-Q@(Q.T@z);K=499.005*(lim*(q[0]/365.25)**2)**(1/3);return np.r_[z,max(0,(q[4]+q[5])/K-1)*30,max(0,np.hypot(v[1],v[2])-.87)*200,max(0,-q[4])*.1,max(0,-q[5])*.1]
    e=max(p[1],.02);b=None
    s=least_squares(r,[np.log(p[0]),e*np.cos(p[3]),e*np.sin(p[3]),p[2],p[4]/1000,p[5]/1000],x_scale=[.01,.1,.1,.05,.1,.1],max_nfev=150);return un(s.x),float((s.fun**2).sum()),s
def search(R,Tm,sl=(0,0),PP=None,nt=24,nw=36,lim=20.,top=14):
    if PP is None:PP=laps(span=np.ptp(R[:,0]))
    w=1/R[:,3];N=nuis(R,Tm,sl);Q,_=np.linalg.qr(N*w[:,None]);y=R[:,2]*w;y=y-Q@(Q.T@y);x=R[:,0]-Tm;g=grid(x,R[:,1],np.c_[y,w],Q,PP,EE,nt,nw,lim);c0=y@y;ch=c0+g[:,0]
    # best local minima, polished
    i=[j for j in range(len(ch)) if ch[j]==ch[max(0,j-3):j+4].min()];i=sorted(i,key=lambda j:ch[j])[:top];S=[]
    for j in i:
        try:p,c,_=polish(g[j,1:],R,Tm,N,lim);S.append((c,p))
        except Exception:S.append((ch[j],tuple(g[j,1:])))
    S.sort(key=lambda a:a[0]);return dict(PP=PP,ch=ch,c0=c0,dof=len(R)-N.shape[1]-6,sol=S)
def polishP(p,R,Tm,N,lim=20.):
    """best orbit with the lap held fixed"""
    from scipy.optimize import least_squares
    w=1/R[:,3];x=R[:,0]-Tm;Q,_=np.linalg.qr(N*w[:,None]);P=p[0];K=499.005*(lim*(P/365.25)**2)**(1/3)
    def un(v):return P,min(np.hypot(v[0],v[1]),.9),v[2],np.arctan2(v[1],v[0]),abs(v[3])*1000,abs(v[4])*1000
    def r(v):
        q=un(v);z=(R[:,2]-curve(q,x,R[:,1]))*w;z=z-Q@(Q.T@z);return np.r_[z,max(0,(q[4]+q[5])/K-1)*30,max(0,np.hypot(v[0],v[1])-.87)*200]
    e=max(p[1],.02);s=least_squares(r,[e*np.cos(p[3]),e*np.sin(p[3]),p[2],p[4]/1000,p[5]/1000],x_scale=[.1,.1,.05,.1,.1],max_nfev=60);return float((s.fun**2).sum()),un(s.x)
def full(t,lo=50.,hi=6000.,step=90.,useS=True,R=None,keep=60.):
    """search + profile over the lap. returns dict"""
    if R is None:
        LC=survey(t) if useS else [];O,inf=pieces(t,LC,step) if LC else (None,{});R,Tm=data(t,O);sl=[slide(fit_(t),k)[1]!=0 for k in(0,1)]
    else:R,Tm,sl=R
    span=np.ptp(R[:,0]);PP=laps(lo,hi,max(span,2500.));q=search(R,Tm,sl,PP);N=nuis(R,Tm,sl);b=min(q['sol'],key=lambda a:a[0])
    w=1/R[:,3];Q,_=np.linalg.qr(N*w[:,None]);y=R[:,2]*w;y=y-Q@(Q.T@y);g=grid(R[:,0]-Tm,R[:,1],np.c_[y,w],Q,PP,EE,24,36,20.);ch=q['ch'];s2=max(b[0]/max(q['dof'],1),1.);I=np.flatnonzero(ch<b[0]+max(keep*s2*4,.12*(q['c0']-b[0])));I=I[np.argsort(ch[I])][:140];pr=ch.copy()
    for i in I:
        try:pr[i]=min(pr[i],polishP(g[i,1:],R,Tm,N)[0],polishP((PP[i],)+tuple(b[1][1:]),R,Tm,N)[0])
        except Exception:pass
    B=min(b[0],pr.min());far=abs(np.log(PP/b[1][0]))>np.log(1.05);j=int(np.argmin(np.where(far,pr,1e30)));ok=PP[pr<B+s2]
    return dict(t=t,R=R,Tm=Tm,sl=sl,PP=PP,prof=pr,best=b[1],chi=B,dof=q['dof'],c0=q['c0'],next=(PP[j],pr[j]),gap=(pr[j]-B)/s2,range=(min(ok.min(),b[1][0]),max(ok.max(),b[1][0])) if len(ok) else (b[1][0],)*2,span=span,short=(PP[pr<B+25*s2].min() if (pr<B+25*s2).any() else b[1][0]),s2=s2)
def one(t):
    f=f'nob/orb/{t}.pkl'
    if os.path.exists(f):return pickle.load(open(f,'rb'))
    try:r=full(t);os.makedirs('nob/orb',exist_ok=True);pickle.dump(r,open(f,'wb'));return r
    except Exception as e:return dict(t=t,err=repr(e)[:150])
# ---- light travel time + gravity of the other pair (flat system, round pairs): delay = q_other P_in^2/(2 pi P) (1-e^2)^-1.5 (nu - M + e sin nu)
@njit(cache=True,fastmath=True)
def gridg(t,pair,y,Q,PP,EE,nt,nw,lim,PA,PB,qs):
    n=len(t);m=Q.shape[1];out=np.zeros((len(PP),7));w=y[:,1]
    for ip in range(len(PP)):
        P=PP[ip];best=1e30;Kmax=499.005*(lim*(P/365.25)**2)**(1/3)
        for ie in range(len(EE)):
            e=EE[ie];se=np.sqrt(1-e*e);ntt=nt if e>0 else 1
            for it in range(ntt):
                r=np.zeros((6,n))
                for i in range(n):
                    M=2*np.pi*(t[i]/P-it/ntt);M=M%(2*np.pi);E=kep(M,e);cx=np.cos(E)-e;sx=se*np.sin(E);nu=np.arctan2(sx,cx)
                    if nu<0:nu+=2*np.pi
                    g=(nu-M+e*np.sin(nu))/(1-e*e)**1.5/(2*np.pi*P)*86400.;k=int(pair[i])
                    if k==0:r[0,i]=w[i]*cx;r[1,i]=w[i]*sx;r[4,i]=w[i]*g*PA*PA
                    else:r[2,i]=-w[i]*cx;r[3,i]=-w[i]*sx;r[5,i]=w[i]*g*PB*PB
                for q in range(6):
                    for j in range(m):
                        s=0.
                        for i in range(n):s+=Q[i,j]*r[q,i]
                        for i in range(n):r[q,i]-=s*Q[i,j]
                G=r@r.T;h=r@y[:,0]
                for iq in range(len(qs)):
                    qa=qs[iq];qb=1-qa    # weight share of the other pair as seen by A, B
                    gg=qa*qa*G[4,4]+2*qa*qb*G[4,5]+qb*qb*G[5,5];gy=qa*h[4]+qb*h[5]
                    for iw in range(nw):
                        om=2*np.pi*iw/nw;s,c=np.sin(om),np.cos(om);v=np.array([qa*s,qa*c,qb*s,qb*c]);LL=0.;Lg=0.;Ly=0.
                        for a in range(4):
                            Ly+=v[a]*h[a];Lg+=v[a]*(qa*G[a,4]+qb*G[a,5])
                            for b in range(4):LL+=v[a]*v[b]*G[a,b]
                        K=min(max((Ly-Lg)/LL,0.),Kmax) if LL>0 else 0.
                        d=K*K*LL+2*K*Lg+gg-2*K*Ly-2*gy
                        if d<best:best=d;out[ip,0]=d;out[ip,1]=P;out[ip,2]=e;out[ip,3]=it/ntt;out[ip,4]=om;out[ip,5]=K;out[ip,6]=qa
    return out
def curveg(p,x,pair,PA,PB):
    P,e,tau,om,K,qa=p;M=(2*np.pi*(x/P-tau))%(2*np.pi);E=np.array([kep(m,e) for m in M]);cx=np.cos(E)-e;sx=np.sqrt(1-e*e)*np.sin(E);nu=np.arctan2(sx,cx)%(2*np.pi);g=(nu-M+e*np.sin(nu));g=(g+np.pi)%(2*np.pi)-np.pi;g=g/(1-e*e)**1.5/(2*np.pi*P)*D;L=cx*np.sin(om)+sx*np.cos(om);return np.where(pair==0,qa*(K*L+g*PA**2),(1-qa)*(-K*L+g*PB**2))
def polg(p,R,Tm,Q,w,PA,PB,lim=20.,fix=False,soft=None):
    from scipy.optimize import least_squares
    x=R[:,0]-Tm;P0=p[0]
    def un(v):
        P=P0*np.exp(v[5]) if not fix else P0;return P,min(np.hypot(v[0],v[1]),.9),v[2],np.arctan2(v[1],v[0]),abs(v[3])*1000,float(np.clip(v[4],.1,.9))
    def r(v):
        q=un(v);z=(R[:,2]-curveg(q,x,R[:,1],PA,PB))*w;z=z-Q@(Q.T@z);K=499.005*(lim*(q[0]/365.25)**2)**(1/3);return np.r_[z,max(0,q[4]/K-1)*30,max(0,np.hypot(v[0],v[1])-.85)*200,(max(0,.15-v[4])+max(0,v[4]-.85))*100]
    e=max(p[1],.02);v0=[e*np.cos(p[3]),e*np.sin(p[3]),p[2],p[4]/1000,p[5]]+([] if fix else [0.]);s=least_squares(r,v0,x_scale=[.1,.1,.05,.1,.1]+([] if fix else [.01]),max_nfev=80);return float((s.fun**2).sum()),un(s.x)
QS=np.array([.3,.4,.5,.6,.7])
def fullg(t,lo=40.,hi=6000.,step=90.,R=None,keep=60.,npol=140,extra=0.):
    S=fit_(t);PA,PB=S['P']
    if R is None:
        LC=survey(t);O,inf=pieces(t,LC,step) if LC else (None,{});R,Tm=data(t,O);sl=[slide(S,k)[1]!=0 for k in(0,1)]
    else:R,Tm,sl=R
    R=R.copy();R[:,3]=np.hypot(R[:,3],extra);span=np.ptp(R[:,0]);PP=laps(lo,hi,max(span,2500.));N=nuis(R,Tm,sl);w=1/R[:,3];Q,_=np.linalg.qr(N*w[:,None]);y=R[:,2]*w;y=y-Q@(Q.T@y);c0=y@y;x=R[:,0]-Tm
    g=gridg(x,R[:,1],np.c_[y,w],Q,PP,EE,24,24,20.,PA,PB,QS);ch=c0+g[:,0];pr=ch.copy();dof=len(R)-N.shape[1]-6;loc=[j for j in range(len(ch)) if ch[j]==ch[max(0,j-3):j+4].min()];sol=[]
    for j in sorted(loc,key=lambda j:ch[j])[:25]:
        try:sol.append(polg(g[j,1:],R,Tm,Q,w,PA,PB))
        except Exception:pass
    sol.sort(key=lambda a:a[0]);b=sol[0]
    for j in np.argsort(ch)[:npol]:
        try:pr[j]=min(pr[j],polg(g[j,1:],R,Tm,Q,w,PA,PB,fix=True)[0],polg((PP[j],)+tuple(b[1][1:]),R,Tm,Q,w,PA,PB,fix=True)[0])
        except Exception:pass
    s2=max(b[0]/max(dof,1),1.);B=min(b[0],pr.min());far=abs(np.log(PP/b[1][0]))>np.log(1.05);j=int(np.argmin(np.where(far,pr,1e30)));ok=PP[pr<B+s2]
    return dict(t=t,R=R,Tm=Tm,sl=sl,PP=PP,prof=pr,best=b[1],chi=B,dof=dof,c0=c0,sol=sol[:8],next=(PP[j],pr[j]),gap=(pr[j]-B)/s2,range=(min(ok.min(),b[1][0]),max(ok.max(),b[1][0])) if len(ok) else (b[1][0],)*2,span=span,s2=s2,low=PP[pr<B+25*s2].min() if (pr<B+25*s2).any() else b[1][0],high=PP[pr<B+25*s2].max() if (pr<B+25*s2).any() else b[1][0])
def oneg(t):
    f=f'nob/orbg/{t}.pkl'
    if os.path.exists(f):return pickle.load(open(f,'rb'))
    try:r=fullg(t);os.makedirs('nob/orbg',exist_ok=True);pickle.dump(r,open(f,'wb'));return r
    except Exception as e:return dict(t=t,err=repr(e)[:150])
def line_(x):
    b=x['best'];M=(b[4]/499.005)**3/(b[0]/365.25)**2;return '%d lap %.0f (%.0f-%.0f) e %.2f K %.0f q %.2f M %.1f | misfit %.0f/%d flat %.0f | next %.0f gap %.0f | within 25: %.0f-%.0f | span %.0f'%(x['t'],b[0],*x['range'],b[1],b[4],b[5],M,x['chi'],x['dof'],x['c0'],x['next'][0],x['gap'],x['low'],x['high'],x['span'])
