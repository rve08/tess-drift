import warnings;warnings.filterwarnings('ignore')
import csv,os,re,sys,io,json,time,numpy as np,requests
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astroquery.mast import Observations
OUT='/home/claude/tess/lc';os.makedirs(OUT,exist_ok=True)
class Incomplete(Exception):pass
def query(tics):
    """all SPOC 120 s light-curve files for a list of stars; raises instead of pretending there is no data"""
    for k in range(7):
        try:
            o=Observations.query_criteria(target_name=[str(x) for x in tics],obs_collection='TESS',dataproduct_type='timeseries',provenance_name='SPOC')
            d={int(x):set() for x in tics}
            for n,u in zip(o['target_name'],o['dataURL']):
                if str(u).endswith('s_lc.fits'):d[int(n)].add(str(u))
            return d
        except Exception as e:
            err=e;time.sleep(min(60,4*2**k))
    raise Incomplete('query failed: '+repr(err)[:80])
def sector(u):return int(re.search(r'-s(\d{4})-',u)[1])
def one(u):
    for k in range(6):
        try:
            r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=90);r.raise_for_status()
            h=fits.open(io.BytesIO(r.content));d=h[1].data;q=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])
            f=d['PDCSAP_FLUX'][q].astype(float);return h[0].header['SECTOR'],d['TIME'][q].astype(float),f/np.median(f)
        except Exception as e:err=e;time.sleep(min(30,2*2**k))
    raise Incomplete('download failed: '+u[-55:]+' '+repr(err)[:60])
def fetch(tic,U=None):
    fn=f'{OUT}/{tic}.npz'
    if os.path.exists(fn):return dict(np.load(fn))
    U=sorted(U if U is not None else query([tic])[int(tic)])
    if not U:return {}
    with ThreadPoolExecutor(5) as ex: R=list(ex.map(one,U))   # at most 5 requests at a time in total
    R=[r for r in R if len(r[1])>2000]
    if not R:return {}
    z=dict(t=np.concatenate([r[1] for r in R]),f=np.concatenate([r[2] for r in R]),s=np.concatenate([np.full(len(r[1]),r[0]) for r in R]))
    np.savez_compressed(fn,**z);return z
def ph(t,T,P): return (t-T+P/2)%P-P/2
def medbin(x,y,lo,hi,n):
    e=np.linspace(lo,hi,n+1);i=np.digitize(x,e)-1;c=(e[1:]+e[:-1])/2
    m=np.array([np.median(y[i==k]) if (i==k).sum()>2 else np.nan for k in range(n)]);g=np.isfinite(m);return c[g],m[g]
class Tpl:
    def __init__(s,x,y,w0):
        c,m=medbin(x,y,-w0,w0,61);out=np.median(m[np.abs(c)>.75*w0]);d=out-m
        k=np.argmin(np.convolve(m,np.ones(5)/5,'same')[2:-2])+2;s.depth=np.median(np.sort(d)[-4:])
        a=k
        while a>0 and d[a]>.1*s.depth:a-=1
        b=k
        while b<len(d)-1 and d[b]>.1*s.depth:b+=1
        s.cen=(c[a]+c[b])/2;s.hw=max((c[b]-c[a])/2,.02);s.x0=x;s.y0=y
        W=1.7*s.hw;c,m=medbin(x-s.cen,y,-W*1.3,W*1.3,80);s.W=W
        o=np.abs(c)>1.15*s.hw
        p=np.polyfit(c[o],m[o],1) if o.sum()>4 else [0,np.median(m)]
        sh=np.polyval(p,c)-m;sh[np.abs(c)>1.25*s.hw]=0;s.c=c;s.sh=sh/max(sh.max(),1e-9);s.depth=sh.max()
    def __call__(s,x):return np.interp(x,s.c,s.sh,left=0,right=0)
def one_ecl(t,f,T,tp):
    q=np.abs(t-T)<tp.W;x=t[q]-T;y=f[q]
    dt=np.median(np.diff(t));need=2*tp.W/dt
    if q.sum()<.8*need or q.sum()<15 or np.sum(np.abs(x)<tp.hw)<.8*2*tp.hw/dt:return None
    def chi(d):
        M=np.c_[np.ones(len(x)),x,-tp(x-d)];b,*_=np.linalg.lstsq(M,y,rcond=None);r=y-M@b;return r@r,b[2]
    lim=.6*tp.hw;G=np.linspace(-lim,lim,41)
    for it in range(3):
        C=np.array([chi(d)[0] for d in G]);k=int(np.argmin(C))
        if it==0 and k in(0,len(G)-1):return None
        h=G[1]-G[0]
        if it<2:G=np.linspace(G[k]-1.5*h,G[k]+1.5*h,13)
    p=np.polyfit(G-G[k],C,2)
    if p[0]<=0:return None
    d=G[k]-p[1]/(2*p[0]);c0,dep=chi(d);s2=c0/(len(x)-4)
    if dep<.4*tp.depth or dep>2.5*tp.depth or abs(d)>lim:return None
    return T+d,np.sqrt(s2/p[0])
def solve(z,P,t0):
    S=[int(s) for s in np.unique(z['s'])]
    q0={s:z['s']==s for s in S}
    # reference sector: longest usable span near the middle of the data
    mid=np.median([z['t'][q0[s]].mean() for s in S])
    ref=max(S,key=lambda s:q0[s].sum()/ (2 if z['t'][q0[s]].max()-z['t'][q0[s]].min()<2*P else 1)-abs(z['t'][q0[s]].mean()-mid)*1e-3)
    t,f=z['t'][q0[ref]],z['f'][q0[ref]]
    # refine P inside reference sector, find eclipses there
    best=None
    for p in P*(1+np.linspace(-4e-3,4e-3,41)*min(1,P/5)):
        x=((t-t[0])/p)%1;i=(x*150).astype(int);n=np.bincount(i,minlength=150);m=np.bincount(i,f,150)/np.maximum(n,1);v=np.sum((f-m[i])**2)
        if best is None or v<best[0]:best=(v,p,m)
    P=best[1];k=np.argmin(np.convolve(np.r_[best[2][-2:],best[2],best[2][:2]],np.ones(5)/5,'valid'));T=t[0]+(k+.5)/150*P
    w=.12*P;x=ph(t,T,P);q=np.abs(x)<w;tp=Tpl(x[q],f[q],w);T+=tp.cen
    x=ph(t,T,P)%P;q=(x>.2*P)&(x<.8*P);c,m=medbin(x[q],f[q],.2*P,.8*P,90);cs=c[np.argmin(m)];y=ph(t,T+cs,P);q=np.abs(y)<w;ts=Tpl(y[q],f[q],w);cs+=ts.cen
    noise=np.median(np.abs(np.diff(f)))*1.048
    sec_ok=ts.depth>max(2*noise/np.sqrt(max(2*ts.hw*720/4,1)),3e-4) and abs(cs-P/2)<.3*P
    times={}
    order=sorted(S,key=lambda s:abs(z['t'][q0[s]].mean()-T))
    pts=[]
    def meas(s,tpl,T0,P):
        t,f=z['t'][q0[s]],z['f'][q0[s]];r=[]
        for n in range(int(np.ceil((t.min()-T0)/P)),int((t.max()-T0)/P)+1):
            e=one_ecl(t,f,T0+n*P,tpl)
            if e and np.isfinite(e[1]) and e[1]>0:r.append((n,e[0],e[1]))
        return r
    def lin(p):
        a=np.array(p);w=1/(a[:,2]**2+(10/86400)**2);W=w.sum();mx=(w*a[:,0]).sum()/W;my=(w*a[:,1]).sum()/W;v=(w*(a[:,0]-mx)**2).sum()
        if v<=0 or np.ptp(a[:,0])<1:return None
        b=(w*(a[:,0]-mx)*(a[:,1]-my)).sum()/v;return my-b*mx,b
    T0,PP=T,P
    for s in order:
        r=meas(s,tp,T0,PP)
        if r:
            pts+=r;l=lin(pts)
            if l and abs(l[1]/P-1)<.01:
                T0,PP=l
    # second pass, final ephemeris
    pts=[(s,)+e for s in S for e in meas(s,tp,T0,PP)];l=lin([p[1:] for p in pts]) if len(pts)>4 else None
    if not l:return None
    T0,PP=l;sp=[(s,)+e for s in S for e in meas(s,ts,T0+cs,PP)] if sec_ok else []
    return dict(P=PP,T0=T0,cs=cs,dp=tp.depth,ds=ts.depth,hw=tp.hw*24,pri=pts,sec=sp,ref=ref,nsec=len(S))
def sector_means(pts):
    out=[]
    for s in sorted({p[0] for p in pts}):
        a=np.array([p[1:] for p in pts if p[0]==s]);yield s,a
def process(row):
    tic=int(row['tic'])
    try:
        z=fetch(tic)
        if not z:return tic,'no 2-min data',None
        r=solve(z,float(row['period_d']),float(row['t0_btjd']))
        return tic,('ok' if r else 'no fit'),r
    except Exception as e:return tic,'ERR '+repr(e)[:120],None
if __name__=='__main__':
    rows=list(csv.DictReader(open(sys.argv[1])));n=int(sys.argv[2]) if len(sys.argv)>2 else len(rows)
    import pickle;R={};t=time.time()
    U={}
    U={int(k):v for k,v in json.load(open(sys.argv[1].replace('.csv','_urls.json'))).items()}
    for r in rows[:n]:
        try:fetch(int(r['tic']),U[int(r['tic'])])
        except Incomplete as e:print('INCOMPLETE',r['tic'],e,flush=True)
    print('download',round(time.time()-t),'s',flush=True)
    from multiprocessing import Pool
    with Pool(2) as p:
        for tic,st,r in p.imap_unordered(process,rows[:n]):
            R[tic]=(st,r);print(tic,st,'' if not r else f"P={r['P']:.6f} sectors={r['nsec']} pri={len(r['pri'])} sec={len(r['sec'])} depth={r['dp']:.4f}/{r['ds']:.4f}",flush=True)
    pickle.dump(R,open(sys.argv[3] if len(sys.argv)>3 else 'data/claude_raw.pkl','wb'));print('done',round(time.time()-t))
