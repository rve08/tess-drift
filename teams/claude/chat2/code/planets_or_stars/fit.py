"""STAR or PLANET: draws of one outer body whose weight is fixed by the turning, against Gaia's positions and the eclipse clock"""
import sys;sys.path.insert(0,"/home/claude/rv/pl")
from prep import *
import hashlib
L=ctypes.CDLL(D+'orb.so');dp=np.ctypeslib.ndpointer(float,flags='C');L.run.argtypes=[ctypes.c_long,dp]+[ctypes.c_double]*5+[ctypes.c_int]+[dp]*5+[ctypes.c_int,dp,ctypes.c_int]+[dp]*3+[ctypes.c_int,dp,ctypes.c_double,ctypes.c_int,dp,ctypes.c_double,ctypes.c_double,dp]
MJ=9.5458e-4;Z=np.zeros(1)
class Prob:
    def __init__(s,tic,src=None,plx=None,a=None,sa=None,R=None,useclock=True,own=True):
        """tic gives lap, turning, weights; src another star's Gaia positions (control)"""
        s.tic=tic;s.P=EC[tic]['P'];s.e,s.w,_,_=shape(tic);s.M1,_=mass(tic);s.plx=plx if plx is not None else par(tic)[0];s.om=TAB[tic]['w']*1e-3*np.pi/180;s.eo=max(TAB[tic]['ew'],.1*TAB[tic]['w'])*1e-3*np.pi/180
        if a is None: a,sa,s.lib,_=noise(gaia(src or ST[tic]['gaia']['source_id']),s.P)
        s.sa=sa;t,z,e,th,pf=a;w=1/np.hypot(e,sa);B=basis(a,s.P,own)*w[:,None];Q=np.linalg.qr(B)[0];s.a=a;s.G=[t.copy(),np.sin(th),np.cos(th),z-0.,w,Q.copy(order='C')];y=z*w;s.g0=float(y@y-np.sum((Q.T@y)**2))
        # keep the numbers small: take off the best place, motion and parallax first
        q=np.linalg.lstsq(B,y,rcond=None)[0];s.G[3]=z-basis(a,s.P,own)@q;s.n=len(t)
        s.R=clock(tic) if R is None else R;s.fl,s.df=cnoise(s.R);tt=s.R[0];s.tk=np.linspace(tt.min(),tt.max(),24)
        if useclock:
            wc=1/np.hypot(s.R[2],s.fl);C=cbasis(s.R)*wc[:,None];U,S_,_=np.linalg.svd(C,full_matrices=False);U=U[:,S_>1e-8*S_[0]];y=s.R[1]*wc;s.c0=float(y@y-np.sum((U.T@y)**2));s.C=[tt.copy(),s.R[1]-0.,wc,U.copy(order='C')];s.sc=float(np.median(1/wc))
        else: s.c0=0.;s.C=[Z,Z,Z,np.zeros((1,1))];s.sc=5.
        s.uc=useclock
    def run(s,p,pos=True):
        p=np.ascontiguousarray(p,float);o=np.empty((len(p),9));t,sn,cs,y,w,Q=s.G;tc,yc,wc,U=s.C
        L.run(len(p),p,s.P,s.e,s.w,s.M1,s.plx,len(t) if pos else 0,t,sn,cs,y,w,Q.shape[1],Q,len(tc) if s.uc else 0,tc,yc,wc,U.shape[1] if s.uc else 1,U,2400.,len(s.tk),s.tk,1.,1.4,o);return o
    def chi(s,o):
        """both together; the clock gets the un-modelled three-body part as extra noise"""
        f=1+(o[:,8]/s.sc)**2;nc=len(s.C[0]) if s.uc else 0;return o[:,0],o[:,1]/f+(nc-4)*np.log(f)*(nc>4) if s.uc else 0*o[:,0]
    def draw(s,n,rng):
        e=np.sqrt(rng.random(n))*.9;p=np.c_[rng.uniform(np.log(60),np.log(36525),n),e,rng.uniform(-1,1,n),rng.random((n,4))*tau,rng.uniform(.5,1,n),np.abs(rng.normal(s.om,s.eo,n)),rng.random(n)<.5].astype(float);p[:,8]=np.maximum(p[:,8],.05*s.om);return p
    def pen(s,p): 
        bad=(p[:,1]<0)|(p[:,1]>.9)|(abs(p[:,2])>1)|(p[:,7]<.5)|(p[:,7]>1)|(p[:,0]<np.log(60))|(p[:,0]>np.log(36525))|(p[:,8]<=0)
        return np.where(bad,1e9,((p[:,8]-s.om)/s.eo)**2)
    def best(s,p,o,sel,rng,which='all',it=90,m=160):
        """crowd search from the best draws: every member moves along differences of others"""
        def cost(p):
            pe=s.pen(p);p=p.copy();p[:,1]=np.clip(p[:,1],0,.9);p[:,2]=np.clip(p[:,2],-1,1);p[:,8]=np.maximum(p[:,8],1e-3*s.om);o=s.run(p);a,b=s.chi(o);c={'all':a+b,'pos':a,'clk':b}[which]+pe;return np.where(np.isfinite(c)&sel(o),c,1e9),o
        a,b=s.chi(o);c={'all':a+b,'pos':a,'clk':b}[which]+s.pen(p);k=np.where(np.isfinite(c)&sel(o))[0]
        if len(k)<12: return np.inf,None,None
        X=p[k[np.argsort(c[k])[:m]]].copy()
        if len(X)<m: X=X[np.arange(m)%len(X)]
        C,O=cost(X);best0=C.min();same=0
        for i in range(it):
            j=rng.integers(0,m,(3,m));f=rng.choice([.5,.8,1.],(m,1));Y=X+f*(X[j[0]]-X[j[1]])+(rng.random((m,1))<.5)*f*(X[np.argmin(C)]-X)*rng.random((m,1))+rng.normal(0,1,X.shape)*np.array([.002,.003,.005,.01,.01,.01,.02,.01,.02*s.om,0]);Y[:,9]=X[:,9]
            cr=rng.random(X.shape)<.8;Y=np.where(cr,Y,X);D_,OO=cost(Y);h=D_<C;X[h]=Y[h];C[h]=D_[h];O[h]=OO[h]
            if C.min()>best0-.02: same+=1
            else: same=0;best0=C.min()
            if same>25: break
        k=int(np.argmin(C));return float(C[k]),X[k],O[k]
STAR=lambda o:o[:,3]>=80*MJ
class Free:
    """same orbits, but the weight is free: what is there, whatever turns the pair"""
    def __init__(s,pr): s.pr=pr
    def draw(s,n,rng):
        e=np.sqrt(rng.random(n))*.9;return np.c_[rng.uniform(np.log(60),np.log(36525),n),e,rng.uniform(-1,1,n),rng.random((n,4))*tau,rng.uniform(.5,1,n),-np.exp(rng.uniform(np.log(.003),np.log(.7),n)),rng.random(n)<.5].astype(float)
def gof(pr,p): o=pr.run(p);a,b=pr.chi(o);return o,a,b
def go(pr,n=600000,seed=1,free=True,it=220,m=240):
    rng=np.random.default_rng(seed);p=pr.draw(n,rng);o,a,b=gof(pr,p);ok=np.isfinite(a);st=ok&STAR(o);z=pr.g0+pr.c0;r=dict(tic=pr.tic,ngaia=pr.n,noise=pr.sa,nclock=len(pr.C[0]) if pr.uc else 0,floor=pr.fl,g0=pr.g0,c0=pr.c0,ndraw=int(ok.sum()),nstar=int(st.sum()))
    r['share']=float(np.mean((a+b)[st]<z+16)) if st.any() else np.nan;r['share_pos']=float(np.mean(a[st]<pr.g0+16)) if st.any() else np.nan
    def put(tag,c,x,q,ref):
        r[tag]=ref-c
        if x is not None: A,B=pr.chi(q[None]);r.update({tag+'_pos':pr.g0-float(A[0]),tag+'_clk':pr.c0-float(B[0]),tag+'_P3':float(np.exp(x[0])),tag+'_e3':float(x[1]),tag+'_i3':float(np.degrees(np.arccos(np.clip(x[2],-1,1)))),tag+'_mu':float(q[2]),tag+'_M3':float(q[3]),tag+'_a3':float(q[4]),tag+'_g':float(q[5]),tag+'_l3':float(q[6]),tag+'_wob':float(q[7]),tag+'_dark':bool(x[9]>.5),tag+'_x':x.tolist()})
    put('star',*pr.best(p,o,STAR,rng,'all',it,m),z);put('starpos',*pr.best(p,o,STAR,rng,'pos',it,m),pr.g0)
    if pr.uc: put('starclk',*pr.best(p,o,STAR,rng,'clk',it,m),pr.c0)
    put('bd',*pr.best(p,o,lambda o:(o[:,3]>=13*MJ)&(o[:,3]<80*MJ),rng,'all',it,m),z);put('pl',*pr.best(p,o,lambda o:o[:,3]<13*MJ,rng,'all',it,m),z)
    k=np.where(st&((a+b)<(z-r['star'])+16))[0];r['ngood']=len(k)
    if len(k): r.update({nm:np.percentile(o[k,i],[2.5,50,97.5]).tolist() for nm,i in(('M3r',3),('a3r',4),('wobr',7))});r['P3r']=np.exp(np.percentile(p[k,0],[2.5,50,97.5])).tolist()
    if free:
        F=Free(pr);p=F.draw(n,rng);o,a,b=gof(pr,p);old=pr.pen;pr.pen=lambda p:np.where((p[:,1]<0)|(p[:,1]>.9)|(abs(p[:,2])>1)|(p[:,7]<.5)|(p[:,7]>1)|(p[:,0]<np.log(60))|(p[:,0]>np.log(36525))|(p[:,8]>=-.002),1e9,0.)
        put('free',*crowd(pr,p,o,rng,it,m),z)
        # all free orbits nearly as good: how much of the turning can they give? every direction of the pair allowed
        X=chain(pr,r,rng)
        if X is not None:
            oo=pr.run(X);ra=np.abs(oo[:,5])/pr.om;r['ratio']=np.percentile(ra,[2.5,16,50,84,97.5,99.9]).tolist();r['fM3r']=np.percentile(oo[:,3],[2.5,50,97.5]).tolist();r['fa3r']=np.percentile(oo[:,4],[2.5,50,97.5]).tolist();r['fP3r']=np.percentile(np.exp(X[:,0]),[2.5,50,97.5]).tolist();r['fe3r']=np.percentile(X[:,1],[2.5,50,97.5]).tolist();r['sig']=(X[:,1].tolist()[:0])
        pr.pen=old
    return r
def crowd(pr,p,o,rng,it,m):
    # like Prob.best, with the (negative) weight share as ninth number
    def cost(p):
        pe=pr.pen(p);p=p.copy();p[:,1]=np.clip(p[:,1],0,.9);p[:,2]=np.clip(p[:,2],-1,1);p[:,8]=np.minimum(p[:,8],-.001);o=pr.run(p);a,b=pr.chi(o);c=a+b+pe;return np.where(np.isfinite(c),c,1e9),o
    a,b=pr.chi(o);c=a+b;k=np.where(np.isfinite(c))[0]
    if len(k)<12: return np.inf,None,None
    X=p[k[np.argsort(c[k])[:m]]].copy();X=X[np.arange(m)%len(X)];C,O=cost(X)
    for i in range(it):
        j=rng.integers(0,m,(3,m));f=rng.choice([.5,.8,1.],(m,1));Y=X+f*(X[j[0]]-X[j[1]])+(rng.random((m,1))<.5)*f*(X[np.argmin(C)]-X)*rng.random((m,1))+rng.normal(0,1,X.shape)*np.array([.002,.003,.005,.01,.01,.01,.3,.01,.002,0]);Y[:,9]=X[:,9]
        Y=np.where(rng.random(X.shape)<.8,Y,X);D_,OO=cost(Y);h=D_<C;X[h]=Y[h];C[h]=D_[h];O[h]=OO[h]
    pr._X=X;pr._C=C;k=int(np.argmin(C));return float(C[k]),X[k],O[k]
def chain(pr,r,rng,n=2500):
    """random walkers (differential evolution chain) around the free solutions; prior even in log lap and log weight, thermal stretch"""
    X=pr._X[pr._C<pr._C.min()+40].copy()
    if len(X)<20: return None
    X=X[rng.integers(0,len(X),240)]
    def lp(p):
        pe=pr.pen(p);p=p.copy();p[:,1]=np.clip(p[:,1],0,.9);p[:,2]=np.clip(p[:,2],-1,1);p[:,8]=np.minimum(p[:,8],-.001);o=pr.run(p);a,b=pr.chi(o);c=-.5*(a+b+pe)+np.log(np.maximum(p[:,1],1e-3))-np.log(-p[:,8]);return np.where(np.isfinite(c),c,-1e9)
    C=lp(X);S=[]
    for i in range(n):
        j=rng.integers(0,240,(2,240));gm=.55 if i%10 else 1.;Y=X+gm*(X[j[0]]-X[j[1]])*(rng.random(X.shape)<.6)+rng.normal(0,1e-3,X.shape);Y[:,9]=np.where(rng.random(240)<.1,1-X[:,9],X[:,9]);Y[:,6]=np.where(rng.random(240)<.3,rng.random(240)*tau,Y[:,6]);d=lp(Y);h=np.log(rng.random(240))<d-C;X[h]=Y[h];C[h]=d[h]
        if i>n//2 and i%10==0: S.append(X.copy())
    return np.concatenate(S)
if __name__=='__main__':
    import time
    out=D+'res.json';O=json.load(open(out)) if os.path.exists(out) else {}
    for k in (sys.argv[1:] or [k for k in TAB if k not in O and os.path.exists(D+f"ep/{ST[k]['gaia']['source_id']}_EPOCH_ASTROMETRY.csv")]):
        t=time.time()
        try: O[k]=r=go(Prob(k))
        except Exception as e: print(k,'FAIL',repr(e)[:200],flush=True);continue
        json.dump(O,open(out,'w'));f=lambda t:'%.0f (pos %.0f clk %.0f) P3 %.0f M3 %.2f a3 %.1f e %.2f'%tuple(r.get(t+q,np.nan) for q in('','_pos','_clk','_P3','_M3','_a3','_e3'))
        print(k,'n%d s%.3f z %.0f+%.0f'%(r['ngaia'],r['noise'],r['g0'],r['c0']),'| STAR',f('star'),'share %.4f'%r['share'],'| POS',f('starpos'),'| BD %.0f PL %.0f'%(r['bd'],r['pl']),'| FREE',f('free'),'ratio',np.round(r.get('ratio',[]),3).tolist(),'%.0f s'%(time.time()-t),flush=True)
