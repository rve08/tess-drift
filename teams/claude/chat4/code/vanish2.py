import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[_v]='1'
import numpy as np,glob,re,json,time,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
from scipy.optimize import least_squares
CA=os.path.join(os.environ['CS_WORKDIR'],'.cache'); MS=json.load(open(CA+'/ms.json')); DONE={}
from scipy.interpolate import BSpline
from numpy.linalg import lstsq
def raw(tic,s,p):
    d=fits.open(f'{CA}/lc/{tic}_{s}_{p}.fits')[1].data; t=d['TIME'].astype(float); y=d['PDCSAP_FLUX' if 'PDCSAP_FLUX' in d.names else 'SAP_FLUX'].astype(float); q=d['QUALITY']
    ok=np.isfinite(t)&np.isfinite(y)&((q&(1|2|4|8|16|32|128|512|1024|2048|4096))==0 if p=='QLP' else (q&~512)==0); t,y=t[ok],y[ok]; m=np.median(y) if len(y) else 1; return t,y/m if m>0 else y*np.nan
def bin30(t,y):
    ex=np.median(np.diff(t)); 
    if ex>.017: return t,y
    k=np.floor((t-t[0])/(30/1440)).astype(int); u,i,n=np.unique(k,return_inverse=True,return_counts=True); full=n>=.6*(30/1440)/ex; return (np.bincount(i,t)/n)[full],(np.bincount(i,y)/n)[full]
def spline(t,dk=1.):
    C_=[]; cut=np.where(np.diff(t)>.7)[0]+1
    for g in np.split(np.arange(len(t)),cut):
        if len(g)<6: c=np.zeros(len(t)); c[g]=1; C_.append(c); continue
        a,b=t[g[0]],t[g[-1]]; n=max(int(round((b-a)/dk)),1); kn=np.r_[[a]*3,np.linspace(a,b,n+1),[b]*3]; M=np.zeros((len(t),n+3)); M[g]=BSpline.design_matrix(np.clip(t[g],a,b),kn,3).toarray(); C_+=list(M.T)
    return np.array(C_).T
EX=30/1440
def bell(x,w,g):
    z=0
    for a in (-.4,-.2,0,.2,.4): z=z+np.exp(-(np.abs(x+a*EX)/w)**g)
    return z/5
fo=lambda t,T,P:((t-T)/P+.5)%1*P-.5*P
WM=[True]
def wmax(P): return max(max(.16*min(P,1.),.035*P) if WM[0] else .16*P,.0135)
class Sct:
    def __init__(s,tic,sec,p,dk):
        t,y=bin30(*raw(tic,sec,p)); g=np.isfinite(y); t,y=t[g],y[g]; s.t,s.y0,s.sec=t,y,sec; s.B=spline(t,dk); s.set(y); s.tm=np.median(t)
    def set(s,y): s.y=y; s.w=np.ones(len(y)); s.pr()
    def pr(s): s.Q,_=np.linalg.qr(s.B*s.w[:,None]+0); s.r0=s.w*s.y; s.r0=s.r0-s.Q@(s.Q.T@s.r0)
    def fit(s,X):
        X=X*s.w[:,None]; X=X-s.Q@(s.Q.T@X); G=X.T@X+1e-9*np.eye(X.shape[1]); d=np.linalg.solve(G,X.T@s.r0); return d,s.r0-X@d,X,G
    def clean(s,X,k=5):
        for _ in range(3):
            d,r,_x,_g=s.fit(X); z=1.4826*np.median(np.abs(r[s.w>0]))+1e-9; bad=(np.abs(r)>k*z)&(s.w>0)
            # only upward outliers or isolated points are thrown out
            iso=bad&~np.r_[bad[1:],False]&~np.r_[False,bad[:-1]]
            if not (iso|(bad&(r>0))).any(): break
            s.w[iso|(bad&(r>0))]=0; s.pr()
def colm(S,E,sh): return np.array([-bell(fo(S.t,e['T']+x,e['P']),e['w'],e['g']) for e,x in zip(E,sh)]).T
class Star:
    def __init__(s,tic,src=None,pairs=None,dk=None):
        s.tic=tic; m=MS[tic]; s.pairs=pairs or m['pairs'][:2]; av={p:sorted(int(re.search(rf'{tic}_(\d+)_',f)[1]) for f in glob.glob(f'{CA}/lc/{tic}_*_{p}.fits')) for p in ('QLP','TESS-SPOC','SPOC')}
        s.src=src or max(('QLP','TESS-SPOC','SPOC'),key=lambda p:len(av[p])); Pm=min(p['P'] for p in s.pairs); dk=dk or 1.
        s.S=[]
        for sec in av[s.src]:
            try:
                x=Sct(tic,sec,s.src,dk)
                if len(x.t)>250 and np.std(x.y)<.5: s.S.append(x)
            except Exception as ex_: pass
    def start(s):
        """find the four eclipses in the sector nearest the published dates, then follow the clocks outward"""
        T0=[p['T'] for p in s.pairs if np.isfinite(p['T'])]; tm=np.array([x.tm for x in s.S]); h=int(np.argmin(np.abs(tm-T0[0]))) if T0 else len(tm)//2; H=s.S[h]; s.h=h; E=[]
        order=sorted(range(2),key=lambda i:-np.nan_to_num(s.pairs[i]['dp'],nan=.01)); s.K='AB'
        def ini(p): w=p['wp']/24/2.6 if np.isfinite(p['wp']) else min(.05,.08*p['P']); return float(np.clip(w,.015,min(.12*p['P'],wmax(p['P'])*.9)))
        def scan(E,P,w,lo=0,hi=1,T=0,n=None):
            n=n or int(np.clip(P*(hi-lo)/(w*.35),12,400)); o=[]
            for ph in np.linspace(lo,hi,n,endpoint=hi-lo<1):
                e=E+[dict(T=T+ph*P,P=P,w=w,g=2.5)]; d,r,_,_=H.fit(colm(H,e,[0]*len(e))); o.append(((r**2).sum() if d[-1]>0 else 1e9,e[-1]['T'],d[-1]))
            return min(o)
        for i in order:
            p=s.pairs[i]; w=ini(p)
            if np.isfinite(p['T']): T=p['T']+np.round((H.tm-p['T'])/p['P'])*p['P']; b=scan(E,p['P'],w,-.12,.12,T) if abs(H.tm-p['T'])<80 else scan(E,p['P'],w,0,1,H.t[0])
            else: b=scan(E,p['P'],w,0,1,H.t[0])
            E.append(dict(T=b[1],P=p['P'],w=w,g=2.5,n='AB'[i]+'p'))
            f=p['ph'] if np.isfinite(p['ph']) else None
            b2=scan(E,p['P'],w,f-.06,f+.06,b[1]) if f else scan(E,p['P'],w,.12,.88,b[1]); E.append(dict(T=b2[1],P=p['P'],w=w,g=2.5,n='AB'[i]+'s'))
        s.E=sorted(E,key=lambda e:e['n'])
    def shape(s,use=None,it=1):
        """widths and steepness from the best sectors together"""
        use=use or [s.S[s.h]]
        def res(x):
            E=[dict(e,w=np.exp(x[3*i+1]),g=2+6/(1+np.exp(-x[3*i+2]))) for i,e in enumerate(s.E)]; return np.concatenate([S.fit(colm(S,E,[x[3*i]*.01+S.sh[i] for i in range(len(E))]))[1]/S.sg for S in use])
        x0=np.concatenate([[0,np.log(e['w']),-np.log(6/np.clip(e['g']-2,.05,5.9)-1)] for e in s.E]); lo=np.concatenate([[-3,np.log(.012),-5] for e in s.E]); hi=np.concatenate([[3,np.log(wmax(e['P'])),5] for e in s.E]); hi=np.maximum(hi,lo+.1); x0=np.clip(x0,lo+1e-3,hi-1e-3)
        z=least_squares(res,x0,bounds=(lo,hi),diff_step=.02,max_nfev=12,x_scale=np.tile([1,.3,1.],len(s.E)))
        for i,e in enumerate(s.E): e['w']=float(np.exp(z.x[3*i+1])); e['g']=float(2+6/(1+np.exp(-z.x[3*i+2]))); e['T']+=z.x[3*i]*.01
    def follow(s):
        """time shift of each eclipse kind per sector, running clock per pair; weak ones take the clock's time"""
        n=len(s.E); clk={k:[] for k in 'AB'}; tm0=s.S[s.h].tm
        for S in sorted(s.S,key=lambda S:abs(S.tm-tm0)):
            pre=[]
            for k in 'AB':
                c=clk[k]; P=[e['P'] for e in s.E if e['n'][0]==k][0]
                if len(c)>=2 and np.ptp([q[0] for q in c])>60: a=np.array(c); w=1/np.hypot(a[:,2],.004); w=w/(1+np.abs(a[:,0]-S.tm)/400); pre.append(np.polyval(np.polyfit(a[:,0]-S.tm,a[:,1],1,w=w),0))
                else: pre.append(c[-1][1] if c else 0.)
            pr={k:v for k,v in zip('AB',pre)}; K=[e['n'][0] for e in s.E]; S.sh=np.array([pr[k] for k in K]); new=S is s.S[s.h]
            S.clean(colm(S,s.E,S.sh)) if new else None
            for rep in range(2):
                for k in sorted('AB',key=lambda k:-s.dep[k]):
                    P=[e['P'] for e in s.E if e['n'][0]==k][0]; wd=min(e['w'] for e in s.E if e['n'][0]==k); gap=abs(S.tm-tm0) if not clk[k] else min(abs(S.tm-q[0]) for q in clk[k]); span=.02 if new else min(.5*P if len(clk[k])<3 else .25*P,.03+gap*2e-4*(3 if len(clk[k])<3 else 1)); span=span if rep==0 else .03
                    st=max(.3*wd,.003) if rep==0 else .003; ids=np.array([q==k for q in K]); o=[]
                    for dt in np.arange(-span,span+st/2,st): sh=S.sh+ids*dt; d,r,_,_=S.fit(colm(S,s.E,sh)); o.append(((r**2).sum(),dt))
                    S.sh=S.sh+ids*min(o)[1]
            S.clean(colm(S,s.E,S.sh)); d,r,X,G=S.fit(colm(S,s.E,S.sh)); S.sg=1.4826*np.median(np.abs(r[S.w>0])); 
            # each kind by itself (orbit that turns): small extra shift
            for i,e in enumerate(s.E):
                o=[]
                for dt in np.arange(-.02,.0201,.004): sh=S.sh.copy(); sh[i]+=dt; dd,rr,_,_=S.fit(colm(S,s.E,sh)); o.append(((rr**2).sum(),dt,dd[i]))
                b=min(o); dz=[q for q in o if abs(q[1])<1e-9][0][0]-b[0]
                if dz>25*S.sg**2 and b[2]/S.err(X,r,G)[i]>8: S.sh[i]+=b[1]
            d,r,X,G=S.fit(colm(S,s.E,S.sh)); er=S.err(X,r,G); S.d,S.er=d,er
            for k in 'AB':
                ids=[i for i in range(n) if K[i]==k]; sn=max(d[i]/er[i] for i in ids)
                if sn>8: j=max(ids,key=lambda i:d[i]/er[i]); clk[k].append((S.tm,S.sh[j],er[j]/max(d[j],1e-6)*s.E[j]['w']))
            S.weak={k:max(d[i]/er[i] for i in range(n) if K[i]==k)<=8 for k in 'AB'}
        s.clk=clk
    def weakfix(s):
        for S in s.S:
            for k in 'AB':
                if S.weak[k] and len(s.clk[k]):
                    a=np.array(sorted(s.clk[k])); v=np.interp(S.tm,a[:,0],a[:,1]); 
                    if len(a)>1 and not a[0,0]<S.tm<a[-1,0]: q=a[:3] if S.tm<a[0,0] else a[-3:]; v=np.polyval(np.polyfit(q[:,0]-S.tm,q[:,1],1),0) if np.ptp(q[:,0])>60 else v
                    for i,e in enumerate(s.E):
                        if e['n'][0]==k: S.sh[i]=v
            d,r,X,G=S.fit(colm(S,s.E,S.sh)); S.d,S.er=d,S.err(X,r,G)
def _err(S,X,r,G):
    q=r[S.w>0]; ac=1+2*sum(max(np.corrcoef(q[:-j],q[j:])[0,1],0) for j in range(1,10)); return np.sqrt(np.diag(np.linalg.pinv(G))*(1.4826*np.median(np.abs(q)))**2*ac)
Sct.err=_err
def run_star(tic,src=None,pairs=None,S=None):
    s=S or Star(tic,src,pairs)
    if len(s.S)<2: return None
    s.start(); H=s.S[s.h]; H.sh=np.zeros(len(s.E)); d,r,X,G=H.fit(colm(H,s.E,H.sh)); H.sg=1.4826*np.median(np.abs(r)); s.dep={k:max(d[i] for i,e in enumerate(s.E) if e['n'][0]==k) for k in 'AB'}
    s.shape(); H.clean(colm(H,s.E,H.sh)); s.shape(); s.follow()
    good=sorted(s.S,key=lambda S:sum(S.weak.values())*100+S.sg/ max(np.abs(S.d).max(),1e-6))[:4]; 
    for S in good: pass
    s.shape(good); s.follow(); s.weakfix(); return s

def rescue(s):
    """an eclipse that seems gone may only be lost in time: look at every phase before believing it"""
    n=len(s.E); med=np.array([np.median([S.d[i] for S in s.S if not S.weak[s.E[i]['n'][0]]] or [0]) for i in range(n)]); hit=0
    for S in s.S:
        for k in 'AB':
            ids=[i for i in range(n) if s.E[i]['n'][0]==k]; j=max(ids,key=lambda i:med[i]); e=s.E[j]
            if med[j]<=0 or S.d[j]>.6*med[j]: continue
            o=[]
            for dt in np.arange(-.5*e['P'],.5*e['P'],max(.4*e['w'],.004)):
                sh=S.sh.copy(); sh[ids]=dt; d,r,X,G=S.fit(colm(S,s.E,sh)); o.append(((r**2).sum(),dt,d[j]))
            b=min(o)
            sh=S.sh.copy(); sh[ids]=b[1]
            for dt in np.arange(-.02,.0201,.004):
                q=sh.copy(); q[ids]+=dt; d,r,X,G=S.fit(colm(S,s.E,q)); 
                if (r**2).sum()<b[0]: b=((r**2).sum(),b[1]+0,d[j]); sh=q
            d,r,X,G=S.fit(colm(S,s.E,sh)); er=S.err(X,r,G)
            if d[j]/er[j]>8 and d[j]>max(.5*med[j],1.3*S.d[j]): S.sh,S.d,S.er=sh,d,er; S.weak[k]=False; S.resc=k; hit+=1
    return hit
def table(s,floor=.05):
    n=len(s.E); D=np.array([S.d for S in s.S]); Er=np.array([S.er for S in s.S]); tm=np.array([S.tm for S in s.S]); use={}
    for k in 'AB':
        ids=[i for i in range(n) if s.E[i]['n'][0]==k]; sn=[np.sqrt((np.clip(D[:,i]/Er[:,i],0,None)**2).sum()) for i in ids]; use[k]=[i for i,v in zip(ids,sn) if v>6] or [ids[int(np.argmax(sn))]]
    A={k:D[:,use[k]].sum(1) for k in 'AB'}; V_={k:np.sqrt((Er[:,use[k]]**2).sum(1)+(floor*A[k])**2) for k in 'AB'}
    o=np.argsort(tm); g=[[o[0]]]
    for a,b in zip(o[:-1],o[1:]): 
        if tm[b]-tm[a]<100: g[-1].append(b)
        else: g.append([b])
    out=[]
    for G in g:
        q=dict(t=tm[G].mean(),n=len(G))
        for k in 'AB':
            w=1/V_[k][G]**2; m=(w*A[k][G]).sum()/w.sum(); e=w.sum()**-.5; 
            if len(G)>1: e=max(e,np.sqrt((w*(A[k][G]-m)**2).sum()/w.sum()/(len(G)-1)))
            q[k]=m; q['e'+k]=e
        out.append(q)
    return out,use
def flag(T_):
    best=None
    for i in range(len(T_)):
        for j in range(i):
            p,q=T_[i],T_[j]; D_=p['A']*q['B']-q['A']*p['B']; e=np.sqrt((p['eA']*q['B'])**2+(p['A']*q['eB'])**2+(q['eA']*p['B'])**2+(q['A']*p['eB'])**2); 
            r=lambda z:max(z['A'],z['eA'])/max(z['B'],z['eB']); size=abs(np.log(r(p)/r(q))); z=abs(D_)/e
            if size>np.log(1.2) and (best is None or z>best[0]): best=(z,np.exp(size),i,j)
    return best or (0,1,0,0)
def full(tic,src=None,pairs=None,S=None):
    s=run_star(tic,src,pairs,S)
    if s is None: return None
    s.nres=rescue(s); s.T,s.use=table(s); s.fl=flag(s.T); return s

import copy, multiprocessing as mp
def plant(s,kind,rng,f=.7):
    """new Star with the same light, but pair k fading in a straight line to f ('fade'), or every sector diluted by random foreign light ('foreign')"""
    n=Star.__new__(Star); n.tic,n.pairs,n.src=s.tic,s.pairs,s.src; tm=np.array([S.tm for S in s.S]); lo,hi=tm.min(),tm.max(); k=rng.choice(list('AB')); sg=rng.choice([0,1]); n.S=[]
    for S in s.S:
        X=copy.copy(S); y=S.y0.copy()
        if kind=='fade':
            u=(S.tm-lo)/(hi-lo); u=u if sg else 1-u; fac=1+(f-1)*u; M=colm(S,s.E,S.sh); ids=[i for i,e in enumerate(s.E) if e['n'][0]==k]; y=y+(fac-1)*(M[:,ids]@S.d[ids])
        else: c=rng.uniform(0,.4); y=1+(y-1)*(1-c)
        X.y0=y; X.set(y); n.S.append(X)
    n.truth=(k,f,sg); return n
def job(a):
    kind,tic,src,f,seed=a; rng=np.random.default_rng(seed)
    try:
        s=full(tic,src) if tic not in DONE else DONE[tic]
        if s is None: return a,None
        if kind=='real': return a,s
        n=full(tic,S=plant(s,kind,rng,f)); return a,(n.fl,n.truth,[(q['t'],q['A'],q['B']) for q in n.T])
    except Exception as e: return a,repr(e)[:120]

def run_jobs(J,label):
    t0=time.time(); out=[]
    with mp.get_context('fork').Pool(2,maxtasksperchild=30) as p:
        for i,r in enumerate(p.imap_unordered(job,J,chunksize=1)):
            out.append(r)
            if i%60==59: print(label,i+1,'of',len(J),round(time.time()-t0),'s',flush=True)
    return out

# ---- stage 2: raw images ----
from astropy.wcs import WCS
def cutlc(f,ra,dec):
    h=fits.open(f); d=h[1].data; q=d['QUALITY']; F=d['FLUX'].astype(float); t=d['TIME'].astype(float); ok=np.isfinite(t)&((q&(1|2|4|8|16|32|128|512|1024|2048|4096))==0)&np.isfinite(F).all((1,2)); F,t=F[ok],t[ok]
    if len(t)<200: return None
    w=WCS(h[2].header); x,y=[float(v) for v in w.all_world2pix([[ra,dec]],0)[0]]; med=np.median(F,0); m=med<=np.percentile(med,25); bg=np.median(F[:,m],1); F=F-bg[:,None,None]
    good=F.sum((1,2)); 
    ix,iy=int(round(x)),int(round(y)); A={r:F[:,iy-r:iy+r+1,ix-r:ix+r+1].sum((1,2)) for r in (1,2)}
    return dict(t=t,F=F,x=x,y=y,A=A,bg=bg,med=np.median(F,0),w=w)
def sct_from(t,y,sec,dk=1.):
    y=y/np.median(y); t,y=bin30(t,y); s=Sct.__new__(Sct); s.t,s.y0,s.sec=t,y,sec; s.B=spline(t,dk); s.set(y); s.tm=np.median(t); return s
def clock_of(s,tm):
    """time shifts of the measured star at another date"""
    T_=np.array([S.tm for S in s.S]); o=np.argsort(T_); return np.array([np.interp(tm,T_[o],np.array([S.sh[i] for S in s.S])[o]) for i in range(len(s.E))])
def rawstar(s,ap,cuts):
    n=Star.__new__(Star); n.tic,n.pairs,n.src,n.E=s.tic,s.pairs,'raw%d'%ap,s.E; n.S=[]
    for sec,c in sorted(cuts.items()):
        S=sct_from(c['t'],c['A'][ap],sec); near=[x for x in s.S if x.sec==sec]; S.sh=near[0].sh.copy() if near else clock_of(s,S.tm)
        S.clean(colm(S,s.E,S.sh)); d,r,X,G=S.fit(colm(S,s.E,S.sh)); S.sg=1.4826*np.median(np.abs(r[S.w>0])); S.d,S.er=d,S.err(X,r,G); S.weak={k:False for k in 'AB'}; n.S.append(S)
    n.T,n.use=table(n); n.fl=flag(n.T); return n
def widths(s,groups=None,rng=np.arange(.35,1.5,.02)):
    """length factor of each pair per season, both eclipses of a pair scaled together, relative to the shape used for all sectors"""
    out=[]
    for q in s.T:
        SS=[S for S in s.S if min(s.T,key=lambda z:abs(z['t']-S.tm)) is q]; row=dict(t=q['t'])
        for k in 'AB':
            c=[]
            for f in rng:
                E=[dict(e,w=e['w']*(f if e['n'][0]==k else 1)) for e in s.E]; c.append(sum((S.fit(colm(S,E,S.sh))[1]**2).sum()/S.sg**2 for S in SS))
            c=np.array(c); j=int(np.argmin(c)); r=np.concatenate([S.fit(colm(S,s.E,S.sh))[1][S.w>0]/S.sg for S in SS]); ac=1+2*sum(max(np.corrcoef(r[:-i],r[i:])[0,1],0) for i in range(1,8)); lim=c<c[j]+max(1,c[j]/len(r))*ac; row[k]=(rng[j],rng[lim].min(),rng[lim].max(),(max(c)-c[j]))
        out.append(row)
    return out
def where(s,sec,c):
    """position of the light that goes missing in each eclipse kind, in arcsec from the star"""
    S=[x for x in s.S if x.sec==sec]; 
    if not S: return {}
    S=S[0]; t=c['t']; o={}; X=[fo(t,e['T']+S.sh[i],e['P']) for i,e in enumerate(s.E)]; yy,xx=np.mgrid[:13,:13]
    for i,e in enumerate(s.E):
        if S.d[i]/S.er[i]<8 or e['w']>.15*e['P']+.0: continue
        oth=np.all([np.abs(X[j])>2.2*s.E[j]['w'] for j in range(len(s.E)) if j!=i and s.E[j]['w']<.1*s.E[j]['P']] or [np.ones(len(t),bool)],0); inn=oth&(np.abs(X[i])<.6*e['w']); out=oth&(np.abs(X[i])>1.8*e['w'])&(np.abs(X[i])<4*e['w'])
        if inn.sum()<3 or out.sum()<3: continue
        D=np.mean(c['F'][out],0)-np.mean(c['F'][inn],0); er=np.sqrt(np.var(c['F'][out],0)/out.sum()+np.var(c['F'][out],0)/inn.sum()); x0,y0=c['x'],c['y']; m=(np.abs(xx-x0)<3.1)&(np.abs(yy-y0)<3.1)
        f=lambda p:((D-p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/2/p[3]**2)-p[4])/np.maximum(er,np.median(er)))[m]
        z=least_squares(f,[D[m].max(),x0,y0,.9,0],x_scale=[abs(D[m].max())+1e-9,.1,.1,.1,abs(D[m].max())*.1+1e-9]); C=np.linalg.pinv(z.jac.T@z.jac)*max(2*z.cost/m.sum(),1); o[e['n']]=(21*(z.x[1]-x0),21*(z.x[2]-y0),21*np.sqrt(C[1,1]+C[2,2]))
    return o
