from asassn import *
from astropy.time import Time
from astropy.coordinates import SkyCoord,EarthLocation
import astropy.units as u
R=[r for r in csv.DictReader(l for l in open('../raw/asassn_32000625.csv') if l[0]!='#')][::400]
c=SkyCoord(55.988,-71.479,unit='deg');loc=EarthLocation.from_geodetic(-70.8*u.deg,-30.17*u.deg,2200*u.m)
tt=Time([float(r['jd']) for r in R],format='jd',scale='utc',location=loc);b=(tt.tdb+tt.light_travel_time(c)).jd
print('ASAS-SN BJD minus astropy BJD, seconds',np.round((np.array([float(r['bjd']) for r in R])-b)*86400,1))
d=load();F=Fit(d);C=np.hstack([F.B,(F.w*~F.gap)[:,None],(F.w*F.gap)[:,None]]);F.setnoise(C);x=F.solve(C)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,a=plt.subplots(2,2,figsize=(13,7),sharex=True,sharey=True)
for j,B in enumerate('gV'):
    k=F.band==B;nb=F.base.shape[1]
    ph=(F.ph0-(F.w+x[0 if B=='V' else 1]*0)/86400/PIN)                     # frame of the PREDICTED delay, k=1
    # remove camera zero points and block harmonics with an ordinary fit that has free eclipse depths, prediction frame
    f1,g1,f2,g2=ecl(ph);D=np.hstack([F.base,F.B*f1[:,None],F.B*f2[:,None]]);W=1/F.sig;co=np.linalg.lstsq(D*W[:,None],F.m*W,rcond=None)[0]
    clean=F.m-F.base@co[:nb]
    for i,(g,n) in enumerate([(~F.gap,'outside gap'),(F.gap,'inside gap')]):
        s=k&g;p=(ph[s]+.25)%1-.25;y=clean[s];bins=np.linspace(-.25,.75,51);ix=np.digitize(p,bins)-1
        me=[np.median(y[ix==q]) if (ix==q).sum()>3 else np.nan for q in range(50)]
        a[i,j].plot(p,y,'.',ms=1.5,alpha=.4);a[i,j].plot((bins[1:]+bins[:-1])/2,me,'ko',ms=4);xx=np.linspace(-.25,.75,800);e=ecl(xx)
        a[i,j].plot(xx,e[0]+e[2],'r-',lw=1,label='TESS shape');a[i,j].plot(xx,co[nb+(0 if B=='V' else 1)]*e[0]+co[nb+2+(0 if B=='V' else 1)]*e[2],'g-',lw=1,label='fitted depth');a[i,j].set_title(f'{B} {n}, frame of predicted delay');a[i,j].set_ylim(.13,-.05)
a[0,0].legend();plt.tight_layout();plt.savefig('diag1.png',dpi=70)
