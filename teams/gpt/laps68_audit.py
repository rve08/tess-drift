from laps68_lc import *
def screen(r):
    a=[];s=r['source_id'];p=float(r['P_eb']);n=float(r['P_slow'])
    out=dict(source_id=s,tic=r['tic'],A=r['verdict'],P=p,N=n)
    for f,k,tag in files[r['tic']]:
        try:
            q=list(curves(f,k,tag,True))
            t,y=q[0][2:4];raw=np.interp(t,q[-1][2],q[-1][3])
            ix=(y<1+max(.08,10*mad(y)))&np.isfinite(raw)
            t,y,raw=t[ix],y[ix],raw[ix]
            idx=np.floor((t-t.min())/.008).astype(int);b=np.bincount(idx);ok=b>0
            t,y,raw=[np.bincount(idx,weights=v)[ok]/b[ok] for v in (t,y,raw)]
            w=int(.9/np.median(np.diff(t)))*2+1
            y=y/percentile_filter(y,70,size=w,mode='nearest')-1
            raw=raw/np.maximum(percentile_filter(raw,70,size=w,mode='nearest'),.1)-1
            a.append(np.c_[t,y,raw,np.full(len(t),k)])
        except Exception as e:dg.fail(s,'job68 audit sector '+str(k),e)
    if not a:return out
    z=np.vstack(a);t,y,raw,k=z[z[:,0].argsort()].T
    np.save(D/('audit'+s),np.c_[t,y,raw,k])
    u=max(a,key=lambda v:np.ptp(v[:,0]))
    t0,y0=u[:,0],u[:,1]
    pw=LombScargle(t0,y0).autopower(minimum_frequency=.04,maximum_frequency=12,samples_per_peak=10)
    ls=1/pw[0][np.argmax(pw[1])]
    b=BoxLeastSquares(t0,y0).power(1/np.arange(1/min(25,np.ptp(t0)*.75),1/.14,.00035)[::-1],[.032,.065,.115],oversample=3)
    bls=b.period[np.argmax(b.power)]
    out.update(sectors=len(a),cv=fold(t,y,p),raw=fold(t,raw,p),nss=fold(t,y,n),dbl=fold(t,y,p*2),ls=ls,bls=bls)
    return out
files=collections.defaultdict(list)
for r in csv.DictReader(open(root/'lc_choice.csv')):
    f=root/'lc'/r['tic']/r['filename']
    if f.is_file():files[r['tic']].append((f,int(float(r['sector'])),r['provenance'].lower()))
if __name__=='__main__':
    rows=[r for r in csv.DictReader(open(root/'verdicts_all.csv')) if r['group']=='A' and r['has_lc']=='True']
    with ProcessPoolExecutor(4) as pool:save('laps68_audit.csv',list(pool.map(screen,rows)))
