from tri_get import *
from astropy.io import fits
from astropy.time import Time
from astropy.coordinates import get_body_barycentric,SkyCoord
import re,numpy as np
from scipy.optimize import least_squares
from scipy.signal import find_peaks
tic='313490382'; sid='5865138280773978752'
P=3.7204
def mad(x):return np.median(abs(x-np.median(x)))*1.4826
def old(ap=3):
    raw=Path('cache/tri/313490382/asas3.txt').read_text()
    out=[]
    for b in re.split(r'^#dataset=',raw,flags=re.M)[1:]:
        def key(k):return re.search('^#'+k+r'=\s*(\S+)',b,re.M)[1]
        r=float(key('ra'))*15;d=float(key('dec'));u=key('desig')
        sep=3600*np.hypot((r-202.097182)*np.cos(np.deg2rad(d)),d+63.58403)
        good=sep<20 and u=='132823-6335.0'
        print('ASAS3',b.splitlines()[0],u,round(sep,2),good)
        if not good:continue
        for line in b.splitlines()[1:]:
            a=line.split()
            if 'HJD' in a:j=a.index('MAG_'+str(ap))-1
            if len(a)!=13 or a[11] not in ['A','B']:continue
            v=float(a[j]);e=float(a[j+5])
            if 7<v<11 and 0<e<.11:out.append([10+int(b.split()[0]),float(a[0])-7000,v,e])
    a=np.array(out)
    tm=Time(a[:,1]+2457000,format='jd',scale='utc')
    sun=get_body_barycentric('sun',tm).xyz.to_value('au')
    n=SkyCoord(202.097182,-63.58403,unit='deg').cartesian.xyz.value
    a[:,1]=tm.tdb.jd-2457000+n@sun*499.005/86400
    return a
def new():
    rows=[];names=[]
    with open('cache/noorbit/obs/a128902708.csv') as h:
        for a in csv.DictReader(s for s in h if not s.startswith('#')):
            if a['detected']=='1' and a['quality']=='0' and 0<float(a['mag_err'])<.08:
                key=a['band']+a['camera']
                if key not in names:names.append(key)
                rows.append([(20 if a['band']=='V' else 30)+names.index(key),float(a['bjd'])-2457000,float(a['mag']),float(a['mag_err'])])
    print(names)
    return np.array(rows)
def gaia():
    with open('cache/noorbit/tri/'+sid+'.csv') as h:
        a=np.array([[40,float(r['g_obs_time']),float(r['g_mag']),1.086/float(r['g_flux_over_error'])] for r in csv.DictReader(h) if int(r['g_n_obs'] or 0)>=5 and float(r['g_flux_over_error'] or 0)>20 and r['g_mag']])
    a[:,1]=Time(a[:,1]+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
    return a
def ground(ap=3):
    out=[]
    for f in [lambda:old(ap),new,gaia]:
        try:a=f()
        except FileNotFoundError:continue
        for j in np.unique(a[:,0]):
            rows=a[a[:,0]==j]
            if len(rows)<20:continue
            k,t,m,e=rows.T
            z=10**(-.4*(m-np.median(m)))
            print(j,len(t),round(t.min()),round(t.max()),round(np.median(m),4),round(mad(z),4),round(z.min(),3),np.round((t[np.argsort(z)[:8]]-1600)%P,3))
            out.extend(np.c_[k,t,z,e])
    np.savetxt('four_phot'+str(ap)+'.csv',out,delimiter=',',header='camera,t,flux,mag_error')
def peek():
    for k,file,v in products(tic):
        if not file.exists():continue
        d=fits.getdata(file,1);t=d.TIME.astype(float);y=d.SAP_FLUX.astype(float)
        j=np.isfinite(t+y)&(d.QUALITY==0)&(y>0);t=t[j];y=y[j]/np.median(y[j])
        ix=find_peaks(-y,distance=.65/np.median(np.diff(t)),prominence=.05)[0]
        print(k[1:],len(t),np.round(t[ix][:4],4),np.round(y[ix][:4],3),np.round((t[ix][:4]-1600)%P,3))
if __name__=='__main__':
    ground()
    if Path('cache/tri/313490382/obs.json').exists():peek()
