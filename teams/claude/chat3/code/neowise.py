"""NEOWISE test, following RULE_neowise.md."""
from asassn import *
from astropy.time import Time
from astropy.coordinates import SkyCoord,EarthLocation
import astropy.units as u
STAR=SkyCoord(55.98801,-71.47895,unit='deg');GEO=EarthLocation.from_geocentric(0,0,0,unit=u.m)
def bjd(mjd):
    a=Time(mjd,format='mjd',scale='utc',location=GEO);return (a.tdb+a.light_travel_time(STAR)).jd-2457000
def rows(clip=(-.15,.30),bands=('1','2')):
    o=[]
    for f,ext in(('../raw/neowise.csv',''),('../raw/allwise.csv','_ep')):
        for r in csv.DictReader(open(f)):
            if ext=='' and float(r['qual_frame'])<=0:continue
            if not r['qi_fact'] or float(r['qi_fact'])<=0 or float(r['saa_sep'])<=0:continue
            for B in bands:
                i=int(B)-1
                if r[f'w{B}mpro{ext}'] and r[f'w{B}sigmpro{ext}'] and r['moon_masked'][i]=='0' and r['cc_flags'][i]=='0':
                    o.append((float(r['mjd']),float(r[f'w{B}mpro{ext}']),'W'+B,float(r[f'w{B}sigmpro{ext}'])))
    o.sort();mj,m,b,er=[np.array(a) for a in zip(*o)]
    T=bjd(mj);bl=np.r_[0,np.cumsum(np.diff(T)>30)];keep=np.zeros(len(T),bool)
    for g in set(bl):
        for B in set(b):
            i=np.where((bl==g)&(b==B))[0]
            if len(i)>=6:d=m[i]-np.median(m[i]);keep[i]=(d>clip[0])&(d<clip[1])
    return tuple(a[keep] for a in(T,m,b,b,bl,er))
class N(Fit):
    def __init__(s,model=J,harm=2,bands=('1','2'),sel=None,**k):
        T,m,b,cam,bl,er=rows(bands=bands,**k)
        if sel is not None:q=sel(T);T,m,b,cam,bl,er=[a[q] for a in(T,m,b,cam,bl,er)]
        Fit.__init__(s,(T,m,b,cam,bl),model=model,harm=0)
        p=2*np.pi*(s.ph0-s.w/86400/PIN)                       # harmonics common to all visits, in the frame of the predicted delay
        s.base=np.hstack([s.base]+[s.B*f(h*p)[:,None] for h in range(1,harm+1) for f in(np.cos,np.sin)])
        s.visit=np.unique(np.floor(s.T*2),return_inverse=True)[1];s.er=er
sd=lambda a:.5*(np.percentile(a,84,0)-np.percentile(a,16,0))
def run(F,label,n=400):
    one=np.ones(len(F.T))[:,None];C=np.hstack([one,(F.w*~F.gap)[:,None],(F.w*F.gap)[:,None]]);F.setnoise(C);x=F.solve(C);b=F.boot(C,n,x0=x)
    C1=np.hstack([one,F.w[:,None]]);x1=F.solve(C1);b1=F.boot(C1,n,x0=x1)
    print(label,'n',len(F.T),'visits',len(set(F.bl)),'scatter',{c:round(float(F.sig[F.cam==c][0]),4) for c in sorted(set(F.cam))},'| c %.0f+-%.0f k_out %.2f+-%.2f k_gap %.2f+-%.2f | k_all %.2f+-%.2f'%(x[0],sd(b)[0],x[1],sd(b)[1],x[2],sd(b)[2],x1[1],sd(b1)[1]),'depths',np.round(F.depth,2).tolist(),flush=True)
    return x,b,x1,b1
if __name__=='__main__':
    F=N();print('in gap',int(F.gap.sum()),'of',len(F.T),'visit phases',np.round([F.oph[F.bl==g].mean() for g in sorted(set(F.bl))],2))
    x,b,x1,b1=run(F,'NEOWISE W1+W2');np.savez('neo_main.npz',x=x,b=b,x1=x1,b1=b1)
    for B in '12':run(N(bands=(B,)),'W'+B,200)
