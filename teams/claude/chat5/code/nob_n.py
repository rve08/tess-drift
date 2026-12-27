# search on TESS times + single light points (ASAS-SN, later Gaia). Rule: RULE_next_laps.md
import sys,os;sys.path.insert(0,'code')
import nob_o as o,numpy as np,pickle,ctypes,time
_L=ctypes.CDLL('code/nt.so');D=86400.
_d=lambda a:a.ctypes.data_as(ctypes.c_void_p)
class NS:
    def __init__(s,t,gaia=False,add=40.):
        s.t=t;s.S=S=o.fit_(t);R,s.Tm=o.data(t,None,add);s.R=R;s.sl=[o.slide(S,k) for k in(0,1)];fl=[x[1]!=0 for x in s.sl];s.fl=fl;N=o.nuis(R,s.Tm,fl);s.w=1/R[:,3];s.N=N;s.x=np.ascontiguousarray(R[:,0]-s.Tm);s.y=np.ascontiguousarray(R[:,2]);s.k=R[:,1].astype(np.int32)
        A=N*s.w[:,None];Q,r=np.linalg.qr(A);s.Q=np.ascontiguousarray(Q.T);s.S_=np.ascontiguousarray(np.linalg.pinv(A));LC=o.survey(t);O,inf=o.pieces(t,LC);s.pc=O;s.inf=inf;f={k:dict(inf[k]['f']) if k in inf else {} for k in(0,1)}
        if gaia:
            import nob_gl;g=nob_gl.GL(t);s.gl=g;y=g.y/np.median(g.y[g.far])-1;LC=LC+[('G',g.g,y,np.full(len(y),gaia*g.sg))]
            for k in(0,1):f[k]['G']=np.nanmean(list(f[k].values())) if f[k] else 1.
        s.LC=LC;s.f=f;s.nt=[]
        for k in(0,1):
            if S['P'][k]<.35:pass
        s.build()
    def build(s):
        S=s.S;H=[min(.2*S['P'][k],.2) for k in(0,1)];ng=161;s.ng=ng;s.h=np.array(H)*D;s.st=2*s.h/(ng-1);T=[];K=[];Y=[];B=[];TB=[];kk=[]
        for k in(0,1):
            P,T0=S['P'][k],S['T'][k];d=[np.nanmedian(S['E'][k,j][:,2]) for j in range(len(S['sh'][k]))]
            if not np.isfinite(d[0]) or k not in s.inf:continue
            for b in sorted({l[0] for l in s.LC}):
                t=np.concatenate([l[1] for l in s.LC if l[0]==b]);y=np.concatenate([l[2] for l in s.LC if l[0]==b]);e=np.concatenate([l[3] for l in s.LC if l[0]==b]);bad=np.zeros(len(t),bool)
                for ph,w,q in S['sh'][1-k]:bad|=abs(o.fo(t,S['T'][1-k]+ph*S['P'][1-k],S['P'][1-k]))<1.15*w+.02
                if bad.mean()>.45:bad[:]=False
                near=np.zeros(len(t),bool)
                for j,(ph,w,q) in enumerate(S['sh'][k]):near|=abs(o.fo(t,T0+ph*P,P))<H[k]+1.6*w
                g=near&~bad;t,y,e=t[g],y[g],e[g];z=np.zeros((len(t),ng))
                gr=np.linspace(-H[k],H[k],ng)
                for j,(ph,w,q) in enumerate(S['sh'][k]):
                    if j and not np.isfinite(d[j]):continue
                    of=0. if j==0 else (s.sl[k][0]+s.sl[k][1]*(t-s.Tm))/D;z+=d[j]*o.shape(o.fo(t[:,None],T0+(of[:,None] if j else 0)+ph*P+gr[None,:],P),w,q,.001)
                c=np.minimum(((y[:,None]+s.f[k].get(b,1.)*z)/e[:,None])**2,25)-np.minimum((y/e)**2,25)[:,None];T.append(t);K.append(np.full(len(t),k,np.int32));TB.append(c.astype(np.float32));B+=[b]*len(t)
        s.lt=np.concatenate(T);s.lk=np.ascontiguousarray(np.concatenate(K));s.tab=np.ascontiguousarray(np.concatenate(TB));s.lb=np.array(B);x=(s.lt-s.Tm)/1000;C=[]
        for k in(0,1):
            m=s.R[:,1]==k;sec=(m&(s.R[:,5]==1)).any();a=(s.lk==k)*1.
            if m.any():C+=[a,a*x]
            if sec:C.append(a*0)
            if sec and s.fl[k]:C.append(-.5*a*x)
        s.NL=np.ascontiguousarray(np.array(C).T);s.lx=np.ascontiguousarray(s.lt-s.Tm);assert s.NL.shape[1]==s.N.shape[1];s.tab=np.ascontiguousarray(s.tab[np.arange(len(s.lt))])
    def table(s,z):
        """misfit gain of the light for delays z (s)"""
        x=(z+s.h[s.lk])/s.st[s.lk];g=np.clip(x.astype(int),0,s.ng-2);f=x-g;i=np.arange(len(z));v=s.tab[i,g]*(1-f)+s.tab[i,g+1]*f;return np.where((x<0)|(x>=s.ng-1),0,v)
    def steady(s):
        c=s.S_@(s.y*s.w);z=(s.y-s.N@c)*s.w;return float(z@z),float(s.table(s.NL@c).sum())
    def delay(s,p):
        """light delays and TESS model of orbit p=(P,e,tau,om,K,qa), nuisances from TESS"""
        m=o.curveg(p,s.x,s.k,*s.S['P']);c=s.S_@((s.y-m)*s.w);z=(s.y-m-s.N@c)*s.w;return o.curveg(p,s.lx,s.lk,*s.S['P'])+s.NL@c,z,c
    def search(s,lo=50.,hi=6000.,nt=14,nw=14,npol=350,nstart=2,lim=20.,PP=None,init=None,seed=1,y=None,tab=None):
        if PP is None:PP=o.laps(lo,hi,4500.)
        PP=np.ascontiguousarray(PP,float);out=np.zeros((len(PP),8));y=s.y if y is None else np.ascontiguousarray(y);tab=s.tab if tab is None else tab;P2=np.array(s.S['P'],float)**2;I=None if init is None else np.ascontiguousarray(init)
        c=ctypes;_L.search(c.c_int(len(s.x)),c.c_int(s.N.shape[1]),_d(s.x),_d(y),_d(s.w),_d(s.k),_d(s.Q),_d(s.S_),c.c_int(len(s.lx)),_d(s.lx),_d(s.lk),_d(tab),c.c_int(s.ng),_d(s.h),_d(s.st),_d(P2),_d(s.NL),c.c_double(lim),c.c_double(1.),c.c_int(len(PP)),_d(PP),c.c_int(nt),c.c_int(nw),c.c_int(npol),c.c_int(nstart),None if I is None else _d(I),c.c_ulonglong(seed),_d(out));return out
    def full(s,**k):
        """grid, then a second pass that starts each lap from its neighbours' best orbits"""
        a=s.search(**k);PP=a[:,1]
        for sh in(1,-1,2):
            b=np.roll(a,sh,0).copy();b[:,1]=PP;j=np.argsort(a[:,0])[:max(150,len(a)//3)];r=s.search(PP=PP[j],init=b[j,1:8][:,[0,0,1,2,3,4,5]] if False else np.c_[b[j,0],b[j,1:7]],nt=1,nw=1,npol=300,nstart=2,seed=7+sh,**{x:y for x,y in k.items() if x in('lim','y','tab')})
            m=r[:,0]<a[j,0];a[j[m]]=r[m]
        return a
def sumup(a,gap=25.,s2=1.):
    i=int(np.argmin(a[:,0]));B=a[i];near=a[a[:,0]<B[0]+gap*s2];far=abs(np.log(a[:,1]/B[1]))>np.log(1.05);j=int(np.argmin(np.where(far,a[:,0],1e30)));riv=[];L=[B]
    for r in a[np.argsort(a[:,0])]:
        if r[0]>B[0]+gap*s2:break
        if all(abs(np.log(r[1]/q[1]))>np.log(1.05) for q in L):L.append(r)
    return dict(best=B,low=near[:,1].min(),high=near[:,1].max(),next=(a[j,1],a[j,0]-B[0]),rivals=np.array(L[1:6]))
def one(t):
    f=f'nob/ns/{t}.pkl'
    if os.path.exists(f):return pickle.load(open(f,'rb'))
    try:
        a=time.time();s=NS(t);st=s.steady();A=s.full();u=sumup(A);g=[len({int(np.searchsorted([w[0] for w in s.S['sea']],i,'right')) for i in range(s.S['n']) if np.isfinite(s.S['E'][k,0][i,0])}) for k in(0,1)]
        r=dict(t=t,A=A,steady=st,u=u,n=len(s.x),m=s.N.shape[1],nl=len(s.lx),seasons=g,sec=time.time()-a);os.makedirs('nob/ns',exist_ok=True);pickle.dump(r,open(f,'wb'));return r
    except Exception as e:
        import traceback;return dict(t=t,err=repr(e)[:200],tb=traceback.format_exc()[-400:])
def text(r):
    u=r['u'];b=u['best'];M=(b[5]/499.005)**3/(b[1]/365.25)**2;return '%d lap %.0f (25: %.0f-%.0f) e %.2f K %.0f share B %.2f weight %.1f | gain over steady %.0f, TESS misfit %.0f for %d-%d | next lap %.0f +%.0f | light points %d seasons %s %.0fs'%(r['t'],b[1],u['low'],u['high'],b[2],b[5],b[6],M,sum(r['steady'])-b[0],b[7],r['n'],r['m'],u['next'][0],u['next'][1],r['nl'],r['seasons'],r['sec'])
