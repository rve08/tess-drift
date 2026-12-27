from d3_fit import *
from d3_get import zipfile,io
import warnings
warnings.filterwarnings('ignore',message='All-NaN slice encountered')
def extract(t):
    z=zipfile.ZipFile(R/'spec.zip')
    rv={r['transit_id']:r for r in d.read(R/(t+'_rv.csv'))}
    L=[]
    for f in z.namelist():
        if sid[t] not in f:continue
        txt=z.read(f)
        k=txt.splitlines()[1].decode().split(',')[2]
        row=rv[k]
        data=np.genfromtxt(io.BytesIO(txt),delimiter=',',skip_header=1,usecols=(3,4,5))
        L.append((float(row['obs_time_rv']),float(row['radial_velocity']),float(row['radial_velocity_error']),data))
    L.sort()
    x,y,s=np.array([v[:3] for v in L]).T
    x=Time(x+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
    f=np.array([v[3][:,1] for v in L])
    w=L[0][3][:,0]
    return x,y,s,w,f
def check(t):
    x,y,s,w,f=extract(t)
    mu=np.array([849.975,854.375,866.4])
    v=(w[:,None]/mu-1)*299792.458
    grid=np.arange(-210,211,6.)
    # use velocity of line centre relative to median of visits; find spectral frame
    base=np.array([np.array([np.interp(grid,u,flux) for u in v.T]) for flux in f])
    profile=np.nanmedian(base,axis=1)
    vel=grid[abs(grid)<=160][np.argmin(np.nan_to_num(profile[:,abs(grid)<=160],nan=1),axis=1)]
    print(t,'frame',np.round(np.percentile(vel,[10,50,90]),1),np.round(np.polyfit(y,vel,1),2),'continuum depth',np.nanmedian(1-np.nanmin(profile,axis=1)))
    return x,y,s,w,f,mu,v,grid,profile,vel
if __name__=='__main__':
    for t in sid:check(t)
