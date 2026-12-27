from pathlib import Path
import numpy as np, csv,collections
from astropy.time import Time
D=Path('../deepseek3/cache')
I=Path('../deepseek/cache/disc_ir')
def read(p):
    with open(p) as f: yield from csv.DictReader(x for x in f if not x.startswith('#'))
def sep(r):
    return 3600*np.hypot((float(r['ra'])-9.490718)*.4944,float(r['dec'])-60.373201)
def data(loose=False):
    for r in read(D/'asassn_7035080_lc.csv'):
        if (loose or int(r['quality'])==0) and r['detected']=='1' and 0<float(r['mag_err'])<.08:
            yield float(r['bjd'])-2450000,'A'+r['band'],r['camera'],float(r['mag'])
    for r in read(I/'B_ztf_lightcurve.csv'):
        if sep(r)<1.5 and int(r['catflags'])==0 and 0<float(r['magerr'])<.08:
            yield float(r['hjd'])-2450000,r['filtercode'],r['field'],float(r['mag'])
    for r in read(D/'epoch/427087807010098048_EPOCH_PHOTOMETRY.csv'):
        if r['transit_proc_flags']=='564' and int(r['g_n_obs'])>=6:
            for b in ['g','bp','rp']:
                if float(r[b+'_flux_over_error'] or 0)>25:
                    yield float(r[b+'_obs_time'])+5197.5,b.upper(),'G',float(r[b+'_mag'])
    for f in [*I.glob('B_allsky*csv'),I/'B_neowiser_p1bs_psd.csv']:
        for r in read(f):
            if sep(r)>1.5 or int(r['qual_frame'])<5 or r['sso_flg']!='0': continue
            for j,b in enumerate(['w1','w2']):
                if r['cc_flags'][j]=='0' and r['moon_masked'][j]=='0' and r['ph_qual'][j]=='A' and float(r[b+'sigmpro'])<.08:
                    yield float(r['mjd'])-49999.5,b.upper(),'W',float(r[b+'mpro'])
def nightly(loose=False):
    a=collections.defaultdict(list)
    for t,b,c,m in data(loose):
        a[int(t+.5),b,c].append((t,m))
    rows=[(*np.median(v,axis=0),b,c,len(v)) for (_,b,c),v in sorted(a.items())]
    return np.rec.fromrecords(rows,names='t,m,b,c,n')
def norm(r,base,cam=True):
    ref=np.zeros(len(r))
    for b,c in set(zip(r.b,r.c)):
        j=r.b==b
        i=j&(r.c==c)
        ref[i]=np.median(r.m[base&(i if cam and sum(base&i)>=15 else j)])
    return 1-10**(-.4*(r.m-ref))
def date(t):return Time(2450000+t,format='jd').iso[:16]
def fold(t,t0,p):
    k=np.rint((t-t0)/p).astype(int)
    return k,t-t0-k*p
if __name__=='__main__':
    r=nightly()
    y=norm(r,np.ones(len(r),bool))
    for b,c in sorted(set(zip(r.b,r.c))):
        i=(r.b==b)&(r.c==c)
        print(b,c,sum(r.n[i]),sum(i),min(r.t[i]),max(r.t[i]),np.round(np.percentile(y[i],[1,50,90,99,100]),3))
    keep=np.isin(r.b,['G','Ag','AV','zg','zr','zi'])
    for survey in ['A','z','all']:
        i=keep&((np.char.startswith(r.b,survey)) if survey!='all' else True)
        t=r.t[i]; v=np.clip(y[i],-.08,.4)-.10
        def search(p):
            x=(t-9000)%p; j=np.argsort(x)
            x=np.r_[x[j],x[j]+p]; u=np.r_[0,np.cumsum(np.tile(v[j],2))]
            s=u[np.searchsorted(x,x+7)]-u[:-1]; h=s.argmax()
            return s[h],p,(x[h]+3.5+p/2)%p-p/2+9000
        print(survey,max(map(search,np.arange(235,246.001,.01))))
    k,x=fold(r.t,Time('2027-03-02').jd-2450000-7*240.45,240.45)
    for i in np.where(keep&(y>.17))[0]:print('%2d %8.3f %3s %5.1f %5.1f'%(k[i],r.t[i],r.b[i],x[i],y[i]*100))
    print('neighbors')
    for radius in (10,16,30):
        print(radius,sum(10**(-.4*(float(a['phot_g_mean_mag'])-13.627)) for a in read(D/'gaia_neighbours_72arcsec.csv') if 0.1<float(a['sep'])<radius and a['phot_g_mean_mag']))

