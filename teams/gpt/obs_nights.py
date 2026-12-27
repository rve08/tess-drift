import numpy as np,csv,datetime
from astropy.coordinates import get_sun,get_body,EarthLocation,AltAz,SkyCoord
from astropy import units as u
from astropy.time import Time
from astropy.utils import iers
iers.conf.auto_download=False
iers.conf.auto_max_age=None
site=EarthLocation.from_geodetic(4.70,50.88,30)
star=SkyCoord(9.490718,60.373201,unit='deg')
start=Time('2027-02-22T16:00:00',scale='utc')
minute=np.arange(0,15*60+1,3)
t=start+(np.arange(18)[:,None]+minute/1440)*u.day
frame=AltAz(obstime=t,location=site,pressure=0*u.hPa)
sun=get_sun(t).transform_to(frame).alt.deg
st=star.transform_to(frame)
moon=get_body('moon',t,site).transform_to(frame)
j=np.argmin(abs(minute-240))
def clock(m):
    hh,mm=divmod(round(m+17*60),60)
    return f'{hh%24:02d}:{mm:02d}'
def cross(row,level):
    idx=np.where(np.diff((row>level).astype(int)))[0]
    return [minute[k]+3*(level-row[k])/(row[k+1]-row[k]) for k in idx]
def fades(dt):
    return -2.5*np.log10(1-.3595/(1+np.exp((abs(dt)-3.0953)*4.394/2.1306)))
with open('obs_nights.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('date start end alt_start alt_21 az_21 alt_end moon_alt21 moon_az21 moon_sep21 moon_rise_set V r i G low_loss_mag high_loss_mag'.split())
    for i in range(18):
        a,b=cross(sun[i],-18)
        alt=lambda m:round(np.interp(m,minute,st.alt.deg[i]))
        times=[('rise ' if np.interp(m+1,minute,moon.alt.deg[i])>0 else 'set ')+clock(m) for m in cross(moon.alt.deg[i],0) if a<=m<=b]
        dt=t.jd[i,j]-2461467.37018
        m=np.array([13.71,13.47,13.26,13.54])+fades(dt)
        row=[t[i,j].iso[:10],clock(a),clock(b),alt(a),alt(240),round(st.az.deg[i,j]),alt(b),round(moon.alt.deg[i,j]),round(moon.az.deg[i,j]),round(st[i,j].separation(moon[i,j]).deg),'/'.join(times) or '-',*['%.2f'%v for v in m],round(fades(abs(dt)+3),2),round(fades(max(abs(dt)-3,0)),2)]
        w.writerow(row);print(*row)
# AB zero point times effective rectangular band in log wavelength
for D in [.10,.20,.40]:
    A=np.pi*D**2/4
    for mag in [14.5,15]:
        source=3631e-26/6.62607015e-34*np.log(690/560)*10**(-.4*mag)*A*.25*60
        sky=source*10**(.4*(mag-18))*np.pi*5**2
        noise=np.sqrt(source+sky+79*(3**2+.05*60))
        print(D,mag,round(source),round(sky),round(source/noise,1),round(noise/source/np.sqrt(10)*100,2))
