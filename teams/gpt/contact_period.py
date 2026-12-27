from contact_pix import *
from astropy.time import Time
from scipy.sparse import csr_matrix
def read(f):return csv.DictReader(l for l in open(f) if not l.startswith('#'))
def ground():
    data=[]
    for a in read('cache/noorbit/obs/a3888945.csv'):
        if a['quality']=='0' and a['detected']=='1' and 0<float(a['mag_err'])<.08:
            data.append(('A'+a['band'],float(a['bjd'])-2457000,float(a['mag']),a['camera']))
    for a in read(d/'ztf.csv'):
        if int(a['catflags'])==0 and float(a['magerr'])<.08:
            data.append(('Z'+a['filtercode'],float(a['hjd'])-2457000,float(a['mag']),a['oid']))
    for a in read('../deepseek2/cache/triple_eclipses_gaia/epoch_csv/'+sid+'.csv'):
        if a['g_mag'] and int(a['g_n_obs'])>=6 and float(a['g_flux_over_error'])>100:
            t=Time(2455197.5+float(a['g_obs_time']),scale='tcb',format='jd').tdb.jd-2457000
            data.append(('G',t,float(a['g_mag']),'gaia'))
    out=[]
    for b in sorted(set(r[0] for r in data)):
        rows=[r for r in data if r[0]==b]
        if len(rows)<10:continue
        t,y=np.array([r[1:3] for r in rows]).T
        group=np.array([r[3] for r in rows])
        for g in np.unique(group):
            k=group==g;y[k]-=np.median(y[k])
        # Suppress the unrelated scatter introduced by short-period modulation.
        X=basis(t);keep=abs(y)<.27
        for _ in range(3):
            z=solve(X[keep],y[keep]);res=y-X@z
            keep=abs(res)<max(3.5*mad(res),.04)
        night=np.floor(t+.5).astype(int)
        a=np.array([[np.median(t[night==n]),np.median(res[night==n])] for n in np.unique(night)])
        s=max(.006,mad(a[:,1]));print(b,len(t),len(a),s,np.ptp(X@z))
        for ti,yi in a:out.append([b,ti,yi,np.clip(yi/s,-7,7)])
    with open('contact_nights.csv','w',newline='') as h:
        f=csv.writer(h);f.writerow(['band','time','dmag','z']);f.writerows(out)
    return out
def run(rows,which,n=3000):
    # Shuffle night vectors together within each survey, preserving simultaneous colors.
    groups={}
    for b,t,y,v in rows:
        if b[0] in which:groups.setdefault((b[0],int(t+.5)),[]).append((t,v))
    if not groups:return
    g=np.array([r[0] for r in groups]);t,y=np.array([np.mean(a,axis=0) for a in groups.values()]).T
    periods=np.arange(100,200.0001,.005)
    Y=[];rng=np.random.default_rng(600)
    for k in np.unique(g):
        m=g==k;y[m]-=np.mean(y[m])
    v=np.tile(y,(n+1,1))
    for k in np.unique(g):
        m=g==k;v[1:,m]=rng.permuted(v[1:,m],axis=1)
    x=[];j=[]
    for i,ti in enumerate(t):
        ok=np.where(abs(ti-1819.1611-periods*np.rint((ti-1819.1611)/periods))<=.34375)[0]
        x.extend(ok);j.extend([i]*len(ok))
    H=csr_matrix((np.ones(len(x)),(x,j)),shape=(len(periods),len(t)))
    size=np.array(H.sum(axis=1)).ravel();valid=size>=(1 if which=='G' else 3)
    score=(H@y)/np.sqrt(np.maximum(1,size));score[~valid]=-np.inf
    if not valid.any():return
    i=score.argmax();m=np.argmin(abs(periods-154.72));hit=0
    for a in range(1,n+1,150):
        s=(H@v[a:a+150].T)/np.sqrt(np.maximum(1,size[:,None]))
        hit+=sum(s[valid].max(axis=0)>=score[i]-1.e-9)
    print(which,len(t),'free',periods[i],score[i],size[i],hit,n,'fixed',score[m],size[m],flush=True)
    for index in {i,m}:
        print(round(periods[index],4),[(g[k].item(),round(float(t[k]),3),round(float(y[k]),1)) for k in H[index].indices])
if __name__=='__main__':
    rows=ground()
    for w in ['AZG','A','Z','G']:run(rows,w)
