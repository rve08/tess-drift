from des_light import readzip,curves,mad,np,ProcessPoolExecutor
from laps68_get import *
from scipy.ndimage import percentile_filter,median_filter
from astropy.timeseries import LombScargle,BoxLeastSquares
from scipy.signal import find_peaks
from astropy.time import Time
import math
num=dg.num
stars=pick()
info=json.loads((D/'mast.json').read_text())
old=json.loads(Path('cache/length/oldfiles.json').read_text())
def save(path,rows):
    with open(path,'w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader();w.writerows(rows)
def light(i):
    r=stars[i];s=r['source_id'];m=info[s]
    q=[(k,tag,Path(old.get(name,Path('cache/length/lc')/name))) for _,k,tag,name in m['items']]
    if not q:q=sorted((int(f.stem.split('_')[1]),'cut',f) for f in D.glob(s+'_*.zip'))
    a=[]
    for k,tag,f in q:
        try:
            if tag=='cut':t,y=readzip(r,f);raw=y
            else:
                z=list(curves(f,k,tag,True))
                if not z:raise ValueError('no curves')
                _,_,t,y,c=z[0];raw=np.interp(t,z[-1][2],z[-1][3])
            if len(t)<50:raise ValueError('too few points')
            n=np.floor((t-t.min())/.008).astype(int);b=np.bincount(n);ok=b>0
            t,y,raw=[np.bincount(n,weights=v)[ok]/b[ok] for v in (t,y,raw)]
            keep=np.isfinite(t+y+raw)&(y>0)&(y<1+max(.08,10*mad(y)))
            t,y,raw=[v[keep] for v in (t,y,raw)]
            if len(t)<40:raise ValueError('too few clean points')
            w=int(.9/np.median(np.diff(t)))*2+1
            base=percentile_filter(y,70,size=w,mode='nearest')
            raw0=percentile_filter(raw,70,size=w,mode='nearest')
            a.append(np.c_[t,y/base-1,raw/np.maximum(raw0,.1)-1,np.full(len(t),k),y-1])
        except Exception as e:dg.fail(s,'job68 sector '+str(k),e)
    if a:
        z=np.vstack(a);np.save(D/f'lc{i}',z[np.argsort(z[:,0])])
    print(i,len(a),flush=True)
def load(i):return np.load(D/f'lc{i}.npy').T
def fold(t,y,p):
    # cross-validated template. Predict even cycles from odd ones and conversely.
    n=int(min(200,max(32,p/.018)))
    x=(t-t[0])/p;bin_=np.floor((x%1)*n).astype(int)%n
    grp=np.floor(x).astype(int)%2
    pred=np.full(len(y),np.nan)
    for k in [0,1]:
        g=grp==k
        sums=np.bincount(bin_[g],weights=y[g],minlength=n);b=np.bincount(bin_[g],minlength=n)
        z=sums/np.maximum(1,b);v=(~g)&(b[bin_]>0)
        pred[v]=z[bin_[v]]
    valid=np.isfinite(pred)
    if sum(valid)<len(t)*.18 or sum(valid)<30:return 0.
    return 1-np.var(y[valid]-pred[valid])/np.var(y[valid])
def events(t,y,k):
    sig=max(.0003,mad(np.diff(y))/1.414)
    out=[]
    for j in np.unique(k):
        a,b=t[k==j],y[k==j]
        mid=np.median(b);depth=mid-np.percentile(b,.45)
        hit=(mid-b)>max(depth*.30,sig*4,.001)
        idx=np.where(hit)[0]
        if not len(idx):continue
        for g in np.split(idx,np.where(np.diff(a[idx])>max(.045,3*np.median(np.diff(a))))[0]+1):
            if len(g)>=3:
                out.append((np.average(a[g],weights=(mid-b[g])**2),np.percentile(mid-b[g],90),np.ptp(a[g])))
    return out
def metrics(i):
    r=stars[i];s=r['source_id']
    f=1/num(r,'frequency');n=num(r,'period')
    row=dict(i=i,tic=info[s]['tic'],source_id=s,eb=f,nss=n,kind=r['solution_type'],depth=num(r,'derived_primary_ecl_depth'),width=num(r,'derived_primary_ecl_duration'))
    if not (D/f'lc{i}.npy').exists():return row
    t,y,raw,sec,original=load(i);a=events(t,y,sec)
    np.savetxt(D/f'events{i}.txt',np.array(a),fmt='%.7f')
    noise=mad(np.diff(y))/1.414
    # free period discovery on individual sectors. The source period test separately uses the entire baseline.
    pf=[];best=[];ww=[]
    for k in np.unique(sec):
        b=sec==k;t0=t[b];y0=y[b]
        if np.ptp(t0)<3:continue
        pw=LombScargle(t0,y0).autopower(minimum_frequency=.04,maximum_frequency=12,samples_per_peak=8)
        j=np.nanargmax(pw[1]);pf.append(1/pw[0][j]);ww.append(pw[1][j])
        pmin=.14;pmax=min(25,np.ptp(t0)*.75)
        freqs=np.arange(1/pmax,1/pmin,.0006)
        model=BoxLeastSquares(t0,y0)
        z=model.power(1/freqs[::-1],[.032,.065,.115],oversample=3)
        best.append(z.period[np.argmax(z.power)])
    ep=(num(r,'reference_time')+2455197.5-2457000)+num(r,'derived_primary_ecl_phase')*f
    d=(t-ep+f/2)%f-f/2
    x=np.abs(d)<max(.012,min(.16,num(r,'derived_primary_ecl_duration')*.32)*f)
    def drop(b):return np.median(b)-np.median(b[x]) if x.any() else 0
    z=[fold(t,y,p) for p in (f,f*2,f/2,n)]
    sig=drop(y)
    unique=len(np.unique(np.rint((t[x]-ep)/f)))
    # sample actual accepted time stamps over equally spaced orbital phases
    # union of actual samples and gaps, integrating a finite 6-hour eclipse
    def prob(t,period,width=.25):
        a=np.sort(t%period);gap=np.diff(np.r_[a,a[0]+period])
        return np.minimum(gap,width).sum()/period
    first=t[sec==min(sec)]
    row.update(sectors=len(np.unique(sec)),count=len(t),span=np.ptp(t),rms=noise,depthT=drop(y),depthRaw=drop(raw),cycles=unique,cvEB=z[0],cvDouble=z[1],cvHalf=z[2],cvNSS=z[3],cvRaw=fold(t,raw,f),pLS=np.median(pf),ls=np.median(ww),pBLS=np.median(best),events=len(a),pFirst=prob(first,n),pAll=prob(t,n),pTwoDay=prob(t,n,2))
    return row
def run(i):
    try:return metrics(i)
    except Exception as e:dg.fail(stars[i]['source_id'],'68 period',e);return dict(i=i)
if __name__=='__main__':
    import sys
    with ProcessPoolExecutor(4) as pool:
        if 'extract' in sys.argv:list(pool.map(light,range(60)))
        if 'fit' in sys.argv:save('laps68_metrics.csv',list(pool.map(run,range(60))))
