# eclipse times of both pairs of a published four-star candidate, sector by sector, in one joint fit per sector
import os
for v in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ.setdefault(v,'1')
import csv,glob,pickle,sys,time,warnings,numpy as np
from scipy.interpolate import BSpline
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
S={int(r['tic']):r for r in csv.DictReader(open('nob/stars.csv'))}
def load(t):
    out=[]
    F={}
    for f in glob.glob(f'nob/lc/{t}_*.npz'):
        a=os.path.basename(f)[:-4].split('_');F.setdefault(int(a[2]),{})[a[1]]=f
    for f in [v[k] for v in F.values() for k in [next(q for q in('spoc','2min','qlp','none') if q in v)]]:
        _,k,s=os.path.basename(f)[:-4].split('_')
        if k=='none':continue
        d=np.load(f);T,y=d['t'],d['f'];o=np.argsort(T);T,y=T[o],y[o];md=np.median(y)
        if not md>0:continue
        y=y/md;ex=np.median(np.diff(T))
        if ex<.0062:
            b=np.floor(T*144).astype(int);u,i=np.unique(b,return_inverse=True);c=np.bincount(i);T,y=np.bincount(i,T)/c,np.bincount(i,y)/c;ex=1/144
        z=1.4826*np.median(abs(np.diff(y)))/1.41+1e-6;m=np.r_[False,(y[1:-1]-np.maximum(y[:-2],y[2:]))>6*z,False];T,y=T[~m],y[~m]
        g=y<np.percentile(y,90)+.3;T,y=T[g],y[g]
        if len(T)>150:out.append((int(s),k,T,y,ex))
    return sorted(out,key=lambda l:l[0])
def spl(t,dk):
    C=[];cut=np.where(np.diff(t)>.7)[0]+1
    for g in np.split(np.arange(len(t)),cut):
        if len(g)<8:
            c=np.zeros(len(t));c[g]=1;C.append(c);continue
        a,b=t[g[0]],t[g[-1]];n=max(int(round((b-a)/dk)),1);kn=np.r_[[a]*3,np.linspace(a,b,n+1),[b]*3];M=np.zeros((len(t),n+3));M[g]=BSpline.design_matrix(np.clip(t[g],a,b),kn,3).toarray();C+=list(M.T)
    return np.array(C).T
OF=np.array([-.4,-.2,0,.2,.4])
def shape(x,w,q,ex):
    z=0
    for a in OF:z=z+np.exp(-(np.abs(x+a*ex)/w)**q)
    return z/5
def fo(t,T,P):return ((t-T)/P+.5)%1*P-.5*P
class Star:
    def __init__(s,t,L=None):
        s.t=t;r=S[t];s.P=[float(r['PA']),float(r['PB'])];s.L=load(t) if L is None else L;s.n=len(s.L);s.tm=np.array([l[2].mean() for l in s.L]);dk=np.clip(.45*min(max(s.P),4),.8,1.6);s.Q=[]
        for l in s.L:q,_=np.linalg.qr(np.c_[spl(l[2],dk)]);s.Q.append(q)
        s.w=[np.ones(len(l[2])) for l in s.L];s.off=np.zeros((2,s.n))
        g=np.r_[0,np.flatnonzero(np.diff(s.tm)>60)+1,s.n];s.sea=[np.arange(a,b) for a,b in zip(g[:-1],g[1:])]
    def cols(s,i,k,dt,harm=True):
        """columns of one pair in sector i for time offset dt: main, second, and out-of-eclipse waves"""
        l=s.L[i];P=s.P[k];T0=s.T[k]+s.off[k,i]+dt;c=[-shape(fo(l[2],T0+ph*P,P),w,q,l[4]) for ph,w,q in s.sh[k]]
        if harm and P<8:a=2*np.pi*(l[2]-T0)/P;c+=[np.cos(a),np.cos(2*a),np.sin(a)]
        return c
    def proj(s,i,X):Q=s.Q[i];return X-Q@(Q.T@X)
    def start(s):
        good=max(s.sea,key=lambda g:sum(len(s.L[i][2]) for i in g)-1e-9);s.ref=good;P=s.P;T,Y=[],[]
        for i in good:
            l=s.L[i];T.append(l[2]);y=l[3].copy()
            for _ in range(3):   # baseline on the upper light
                b=s.Q[i]@(s.Q[i].T@y);r=l[3]-b;z=1.48*np.median(abs(r-np.median(r)));y=np.where(r<-1.5*z,b,l[3])
            Y.append(l[3]-b)
        T,Y=np.concatenate(T),np.concatenate(Y);s.T=[T[0],T[0]];nb=[int(np.clip(p/.02,24,500)) for p in P];F=[np.zeros(n) for n in nb]
        ix=[np.floor(((T-T[0])/p%1)*n).astype(int)%n for p,n in zip(P,nb)]
        for _ in range(8):
            for k in(0,1):
                r=Y-F[1-k][ix[1-k]];o=np.argsort(ix[k]);cu=np.searchsorted(ix[k][o],np.arange(nb[k]+1));F[k]=np.array([np.median(r[o[a:b]]) if b-a>1 else 0. for a,b in zip(cu[:-1],cu[1:])]);F[k]-=np.median(F[k]) if P[k]>1.5 else np.percentile(F[k],90)
        s.sh=[];s.F=F
        for k in(0,1):
            n=nb[k];f=F[k];m=max(1,int(round(.06/P[k]*n)));sm=np.convolve(np.r_[f[-m:],f,f[:m]],np.ones(m)/m,'same')[m:-m] if m>1 else f;ph=(np.arange(n)+.5)/n;j=int(np.argmin(sm));d1=-sm[j]
            def half(j,d):
                a=b=0
                while a<n//3 and sm[(j-a)%n]<-d/2:a+=1
                while b<n//3 and sm[(j+b)%n]<-d/2:b+=1
                return max((a+b)/2/n*P[k],.02)
            w1=min(half(j,d1),.16*P[k]);s.T[k]=T[0]+ph[j]*P[k];x=abs((ph-ph[j]+.5)%1-.5)*P[k];ok=x>max(2.6*w1,.12*P[k]);j2=int(np.argmin(np.where(ok,sm,9)));d2=-sm[j2];z=1.48*np.median(abs(sm-np.median(sm)));w2=min(half(j2,d2),.16*P[k])
            s.sh.append([[0.,1.2*w1,2.5]]+([[(ph[j2]-ph[j])%1,1.2*w2,2.5]] if d2>3*z and d2>.0008 and d2>.03*d1 else []))
        s.Tm0=T.mean()
        for k in(0,1):s.T[k]+=round((s.Tm0-s.T[k])/P[k])*P[k]
    def cost(s,i,cs):
        w=s.w[i][:,None];X=s.proj(i,np.array(cs).T);y=s.r0[i];d=np.linalg.lstsq(X*w,y*w[:,0],rcond=None)[0];r=(y-X@d)*w[:,0];return r@r,d,r
    def track(s,hw=None):
        s.r0=[s.proj(i,l[3]) for i,l in enumerate(s.L)]
        o=np.argsort(abs(s.tm-s.Tm0))
        for i in o:
            for rnd in range(2):
                for k in(0,1):
                    P=s.P[k];h=min(.2*P,.2) if hw is None else hw;h=h if rnd==0 else min(h,.05);g=np.linspace(-h,h,int(2*h/min(.25*s.sh[k][0][1],.02))+3);oth=s.cols(i,1-k,0.);C=[]
                    for x in g:
                        c,d,_=s.cost(i,s.cols(i,k,x,False)[:len(s.sh[k])]+oth);nn=len(s.sh[k]);C.append(c if d[0]>0 else 1e9)
                    s.off[k,i]+=g[int(np.argmin(C))]
        s.relin()
    def relin(s):
        for k in(0,1):
            x=s.tm-s.Tm0;o=s.off[k]
            if s.n<2 or np.ptp(x)<20:continue
            f=np.polyfit(x,o,1)
            for _ in range(5):
                r=o-np.polyval(f,x);z=max(1.48*np.median(abs(r)),.003);g=abs(r)<4*z
                if g.sum()<2 or np.ptp(x[g])<20:break
                f=np.polyfit(x[g],o[g],1)
            # new line: T0 and P such that offsets become residuals
            T0=s.T[k];P=s.P[k];s.T[k]=T0+np.polyval(f,T0-s.Tm0);s.P[k]=P*(1+f[0]);s.off[k]=o-np.polyval(f,x)
    def shapes(s):
        """common shapes of the four eclipses: from the three best sectors"""
        z=[np.std(s.r0[i])/np.sqrt(len(s.r0[i])) for i in range(s.n)];I=[i for i in np.argsort(abs(s.tm-s.Tm0))[:4]];v0=[];lo=[];hi=[]
        for k in(0,1):
            for a in s.sh[k]:
                v0+=[a[0],a[1],a[2]];lo+=[a[0]-.03-1e-6,.012,1.3];hi+=[a[0]+.03+1e-6,min(.24*s.P[k],max(.5,2.5*a[1])),12.]
        v0=np.clip(v0,np.array(lo)+1e-4,np.array(hi)-1e-4)
        def put(v):
            j=0
            for k in(0,1):
                for a in s.sh[k]:a[:]=v[j:j+3];j+=3
        fix=[j for j in range(0,len(v0),3) if v0[j]==0 or abs(v0[j])<1e-3]
        def f(v):
            v=v.copy()
            for k,j in((0,0),(1,3*len(s.sh[0]))):v[j]=0.
            put(v);return np.concatenate([s.cost(i,s.cols(i,0,0.)+s.cols(i,1,0.))[2]/s.sg[i] for i in I])
        s.sg=[1.48*np.median(abs(np.diff(l[3])))/1.41+1e-6 for l in s.L];r=least_squares(f,v0,bounds=(lo,hi),x_scale=np.tile([.01,.02,1.],len(v0)//3),max_nfev=12,loss='soft_l1',f_scale=3.);f(r.x)
    def fit(s):
        """time and strength of each eclipse kind per sector; s.E[(k,j)][i]=(offset d, error, depth, error)"""
        s.r0=[s.proj(i,l[3]) for i,l in enumerate(s.L)];s.E={(k,j):np.full((s.n,4),np.nan) for k in(0,1) for j in range(len(s.sh[k]))};K=list(s.E);s.rms=np.zeros(s.n)
        for i in range(s.n):
            l=s.L[i];dt={q:0. for q in K};s.w[i][:]=1
            for it in range(7):
                X=[];D=[]
                for k,j in K:
                    P=s.P[k];ph,w,q=s.sh[k][j];x=fo(l[2],s.T[k]+s.off[k,i]+dt[k,j]+ph*P,P);X.append(-shape(x,w,q,l[4]));h=.002;D.append(-(shape(x-h,w,q,l[4])-shape(x+h,w,q,l[4]))/(2*h))
                H=[]
                for k in(0,1):
                    if s.P[k]<8:a=2*np.pi*(l[2]-s.T[k]-s.off[k,i]-dt[k,0])/s.P[k];H+=[np.cos(a),np.cos(2*a),np.sin(a)]
                A=s.proj(i,np.array(X+H+[np.zeros(len(l[2]))]).T);w=s.w[i];d=np.linalg.lstsq(A*w[:,None],s.r0[i]*w,rcond=None)[0];dp=d[:len(K)]
                B=np.c_[A[:,:-1],s.proj(i,np.array(D).T*dp)]*w[:,None];rr=s.r0[i]*w;v=np.linalg.lstsq(B,rr,rcond=1e-8)[0];res=rr-B@v;m=len(K)+len(H);step=v[m:]
                for q,(kk) in enumerate(K):
                    wd=s.sh[kk[0]][kk[1]][1]
                    if dp[q]>0:dt[kk]=float(np.clip(dt[kk]+np.clip(step[q],-.4*wd,.4*wd),-1.2*wd-.03,1.2*wd+.03))
                if it in(2,4):
                    z=1.48*np.median(abs(res[w>0]));s.w[i]=(abs(s.r0[i]-(np.c_[A[:,:-1],s.proj(i,np.array(D).T*dp)])@v)<5*z).astype(float)
            g=w>0;sg=np.sqrt((res**2).sum()/max(g.sum()-B.shape[1]-s.Q[i].shape[1],5));ac=res/sg;be=1+2*sum(max(np.mean(ac[:-a]*ac[a:]),0) for a in range(1,max(2,int(.1/l[4]))));cv=np.linalg.pinv(B.T@B)*sg**2*min(be,6);s.rms[i]=sg
            for q,kk in enumerate(K):
                k,j=kk;P=s.P[k];x=fo(l[2],s.T[k]+s.off[k,i]+dt[kk]+s.sh[k][j][0]*P,P)[g];wd=s.sh[k][j][1];cen=(abs(x)<wd).sum()*l[4]/wd
                if cen<.8 or dp[q]<=0:continue
                s.E[kk][i]=(s.off[k,i]+dt[kk],np.sqrt(cv[m+q,m+q]),dp[q],np.sqrt(cv[q,q]))
    def go(s):
        s.start();s.track();s.shapes();s.track(.06);s.shapes()
        for _ in range(2):
            s.fit()
            for k in(0,1):
                e=s.E[k,0];ok=np.isfinite(e[:,0])&(e[:,2]>3*e[:,3]);s.off[k][ok]=e[ok,0]
            s.relin()
        s.fit();del s.Q,s.r0;return s
def run(t):
    f=f'nob/fit/{t}.pkl'
    if os.path.exists(f):return t,'have'
    a=time.time()
    try:
        s=Star(t)
        if len(s.sea)<1 or s.n<2:r=(t,'too few sectors',s.n)
        else:s.go();pickle.dump({k:getattr(s,k) for k in('t','P','T','sh','E','tm','sea','rms','n','Tm0','off')}|{'sec':[(l[0],l[1]) for l in s.L]},open(f,'wb'));r=(t,'ok',s.n,round(time.time()-a,1))
    except Exception as e:r=(t,'failed',repr(e)[:120])
    open('nob/run.log','a').write(repr(r)+'\n');return r
