from contact_pix import *
from astropy.coordinates import get_sun,get_body,EarthLocation,AltAz,SkyCoord
from astropy import units as u
from astropy.time import Time
from astropy.utils import iers
iers.conf.auto_download=False
iers.conf.auto_max_age=None
star=SkyCoord(ra,dec,unit='deg')
site=EarthLocation.from_geodetic(4.7,50.88,30)
def trap(x,D,B):return np.clip((D-2*abs(x))/(D-B),0,1)
def fit():
    t,sky,f1,f,f2=np.loadtxt('contact_19.csv',skiprows=1,delimiter=',').T
    t=t-T;A=np.c_[np.ones(len(t)),t,basis(t+T)]
    sel=(abs(t)<2.7)&(abs(t)>.8)
    z=solve(A[sel],f[sel]);w=A[:,2:]@z[2:]
    def resid(p):
        t0,D,B,h=p;L=trap(t-t0,D,B)
        return (A@z-(h+w)*L-f)[abs(t)<.75]
    p=least_squares(resid,[0,1,.28,96]).x
    t0,D,B,h=p;t0+=T
    print('TESS',t0,D,B,h,np.std(resid(p)))
    a=list(csv.DictReader(open('contact_nights.csv')))
    t,y,err=np.array([[float(r['time']),float(r['dmag']),dict(Ag=.026,AV=.028,Zzg=.025,Zzr=.012,G=.006)[r['band']]] for r in a]).T
    n=np.rint((t-t0)/154.73);k=abs(t-t0-154.73*n)<2
    t,y,err,n=t[k],y[k],err[k],n[k]
    # nightly scatter includes the unknown fast phase in partial eclipse
    err=np.hypot(err,.022)
    rng=np.random.default_rng(6004)
    periods=np.arange(154.68,154.7901,.00025)
    centers=t0+np.arange(-6,7)*.01
    Pgrid,Tgrid=np.meshgrid(periods,centers)
    Pgrid=Pgrid.flatten();Tgrid=Tgrid.flatten()
    x=t[None,:]-Tgrid[:,None]-n[None,:]*Pgrid[:,None]
    label=np.array([r['band'] for r in a])[k]
    unique=np.unique(n)
    out=[]
    for dur,bot,dep in [(D,B,.16),(1,.28,.15),(1.12,.24,.17),(.9,.25,.155)]:
        L=trap(x,dur,bot)
        model=L*dep*np.where(label=='Zzr',1.14,1)
        cost=5*np.log1p(((model-y)/err)**2/4)
        scores=np.column_stack([cost[:,n==j].sum(axis=1) for j in unique])
        prior=((Tgrid-t0)/.023)**2+((Pgrid-154.73123)/.293)**2
        val=scores.sum(axis=1)+prior
        j=val.argmin()
        print('fit',dur,bot,dep,Tgrid[j],Pgrid[j],Tgrid[j]+17*Pgrid[j], 'no Gaia points near',sum(label=='G'))
        loo=(val[:,None]-scores).argmin(axis=0)
        print('loo',np.min(Tgrid[loo]+17*Pgrid[loo]),np.max(Tgrid[loo]+17*Pgrid[loo]))
        # Full-grid normalized likelihood, plus reweighting by whole cycle.
        prob=np.exp(-.5*(val-val.min()))
        idx=rng.choice(len(val),3000,p=prob/prob.sum())
        w=rng.multinomial(len(unique),np.ones(len(unique))/len(unique),size=2000)
        ib=(scores@w.T+prior[:,None]).argmin(axis=0)
        print('boot',np.percentile(Tgrid[ib]+17*Pgrid[ib],[2.5,50,97.5]))
        out.extend(zip(Tgrid[idx],Pgrid[idx]))
    tok,per=np.array(out).T
    print('period',np.percentile(per,[2.5,16,50,84,97.5]))
    for j in [17,18,19]:
        a=tok+j*per
        when=np.percentile(a,[2.5,16,50,84,97.5])
        print('event',j,when,utc(when))
        if j==17:
            mid=np.median(a);print('edges',utc(mid+np.array([-D/2,-B/2,0,B/2,D/2])))
            p=154.73123;e=.306412;w=np.deg2rad(110.32)
            for u0 in [0,180,270]:
                v=np.deg2rad(u0)-w
                E=2*np.arctan2(np.sqrt(1-e)*np.sin(v/2),np.sqrt(1+e)*np.cos(v/2))
                dt=p*(E-e*np.sin(E))/(2*np.pi)
                if u0==270:ref=dt
                else:print('velocity dt from peri',u0,dt)
            for v in [-w,np.pi-w]:
                E=2*np.arctan2(np.sqrt(1-e)*np.sin(v/2),np.sqrt(1+e)*np.cos(v/2))
                dt=p*(E-e*np.sin(E))/(2*np.pi)
                print('velocity',utc(mid+((dt-ref+p/2)%p-p/2)))
def utc(a):
    t=Time(a+2457000,format='jd',scale='tdb',location=site)
    return (t-t.light_travel_time(star)).utc.iso
def nights():
    for name,lon,lat in [('Leuven',4.70,50.88),('Arizona',-111.6,32),('Ontario',-79.4,44),('Japan',139.5,36),('India',78.96,32.78),('Kazakhstan',76.9,43.2),('Hawaii',-155.47,19.82)]:
        loc=EarthLocation.from_geodetic(lon,lat)
        time=Time('2027-02-11T00:00:00')+np.arange(0,4,.0034722222222)*u.day
        frame=AltAz(obstime=time,location=loc,pressure=0*u.hPa)
        sun=get_sun(time).transform_to(frame).alt.deg
        st=star.transform_to(frame)
        ok=(sun< -15)&(st.alt.deg>=30)
        idx=np.where(ok)[0]
        for x in np.split(idx,np.where(np.diff(idx)>1)[0]+1):
            if not len(x) or time[x[0]].iso[:10] not in ['2027-02-12','2027-02-13'] and name!='Leuven':continue
            print(name,time[x[0]].iso[:16],time[x[-1]].iso[:16],np.round(st.alt.deg[x[[0,-1]]],1))
        if name=='Leuven':
            for j in range(3):
                ix=j*288+np.array([19,22,25,28])*12
                m=get_body('moon',time[ix],loc).transform_to(frame[ix])
                print(time[ix[0]].iso,np.rint(st.alt.deg[ix]),np.rint(m.alt.deg),np.rint(m.separation(st[ix]).deg))
if __name__=='__main__':fit();nights()
