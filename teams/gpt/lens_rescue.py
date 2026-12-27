from lens_stats import *
from lens_fit import curves,estimate
from astropy.timeseries import BoxLeastSquares
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize_scalar
D=L/'rescue';D.mkdir(exist_ok=True)
def candidate(t,y,p):
    # two disjoint phase minima, no dependence on measured changes
    u=((t-t.min())/p)%1
    n=160
    b=(u*n).astype(int)
    ix=np.argsort(b);g=b[ix];v=y[ix]
    counts=np.bincount(g,minlength=n)
    z=np.array([np.median(v[g==k]) if counts[k] else 1 for k in range(n)])
    z=gaussian_filter1d(z,1,mode='wrap')
    l=z.argmin();a=np.arange(n);distance=np.minimum(abs(a-l),n-abs(a-l))
    m=np.where(distance>.23*n,z,np.inf).argmin()
    if z[l]>.996 or z[m]>.997:return
    q=np.array([l,m])
    # contrast above nearby shoulders, rejecting weak contact-like solutions
    d=(z[(q-23)%n]+z[(q+23)%n])/2-z[q]
    if min(d)<.003 or min(d)/max(d)<.012:return
    w=[]
    for i,depth in zip(q,d):
        lim=z[i]+depth*.5
        a1=next((k for k in range(1,21) if z[(i+k)%n]>lim),21)
        a2=next((k for k in range(1,21) if z[(i-k)%n]>lim),21)
        w.append((a1+a2-1)/n)
    if max(w)>.145 or sum(w)>.225:return
    # maximize between-bin variance of both minima
    predicted=np.interp(u*n-.5,np.arange(n),z,period=n)
    score=np.sum((y-1)**2-(y-predicted)**2)
    return score,p,t.min()+(q+.5)*p/n,np.clip(np.array(w)*1.9,.04,.22)
def period_search(items,p0):
    a=[]
    for item in items:
        try:i,k,t,y,c=next(curves(source(item),item[1],item[2]))
        except Exception:continue
        stride=max(1,len(t)//600)
        a.extend(np.c_[t[::stride],y[::stride]])
    if len(a)<150:return
    t,y=np.array(a).T
    y=np.clip(y,.05,1.08)
    rng=np.random.default_rng(501)
    ix=rng.choice(len(t),min(2300,len(t)),replace=False)
    span=np.ptp(t)
    B=BoxLeastSquares(t[ix],y[ix])
    periods=[p0]
    for lo,hi,dur in [(.5,2,[.045,.09,.16]),(2,7,[.09,.17,.27]),(7,15,[.15,.28,.45])]:
        grid=np.exp(np.arange(np.log(lo),np.log(hi),dur[0]*.39/span))
        res=B.power(grid,dur,oversample=3)
        p=res.period[np.argmax(res.power)]
        def loss(u):
            return -B.power(np.array([u]),dur,oversample=8).power[0]
        u=minimize_scalar(loss,bounds=(p*(1-dur[0]/span),p*(1+dur[0]/span)),method='bounded',options={'xatol':1.e-7}).x
        periods.extend([u,2*u,.5*u])
    cands=[candidate(t,y,p) for p in periods if 1<=p<=15]
    cands=[v for v in cands if v is not None]
    if not cands:return
    best=max(cands,key=lambda z:z[0])
    # avoid reporting doubled period of an existing two-dip pair
    for v in cands:
        if v[1]<.6*best[1] and v[0]>.98*best[0]:best=v
    return best
def fit(r):
    tic=r['tic'];s=r['source_id'];f=D/(tic+'.csv')
    if f.exists():return
    items=[v for v in options(r) if source(v).exists()]
    ans=period_search(items,float(r['inner']))
    if ans is None:
        err(s,'length rescue','no two separated robust minima at 1-15 days');return
    score,p,ep,w=ans
    sep=abs((ep[0]-ep[1])/p);sep=min(sep,1-sep)
    rows=[]
    for item in items:
        u,sec,tag,fn=item
        for i,col,t,y,c in curves(source(item),sec,tag):
            for j in [0,1]:
                z=estimate(t,y,c,p,ep[j],w[j],sep)
                if z is None:err(s,'length rescue',f'{sec} {col} eclipse {j} failed or inadequate coverage')
                else:rows.append(dict(zip('sid sec ap col dip t count dt et width ew depth shape scatter sigma lim'.split(),[s,sec,i,col,j,*z])))
    if rows:
        f.with_suffix('.period').write_text(str(p))
        save(f,rows)
        print(tic,round(float(r['inner']),5),round(p,5),len(rows),flush=True)
def job(r):
    try:fit(r)
    except Exception as e:err(r['tic'],'length rescue',repr(e))
if __name__=='__main__':
    rows=list(csv.DictReader(open('length_final.csv'))) if Path('length_final.csv').exists() else chosen(list(csv.DictReader(open(L/'observed.csv'))))
    todo=[r for r in rows if (fitsdir/(r['tic']+'.csv')).exists() and not reduce(r,fitsdir/(r['tic']+'.csv'))[0]['usable']]
    print(len(todo),flush=True)
    with ProcessPoolExecutor(4) as exe:list(exe.map(job,todo))
