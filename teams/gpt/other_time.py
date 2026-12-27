from lens_fit import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from four_pos import solve as position
import json
def phot(tic,s,ap=-1):
    r=eb[s];d=Path('cache/tri')/tic
    ra=float(r['ra']);dec=float(r['dec'])
    raw=(d/'asas3.txt').read_text()
    out=[]
    for b in re.split(r'^#dataset=',raw,flags=re.M)[1:]:
        def key(k):return re.search('^#'+k+r'=\s*(\S+)',b,re.M)[1]
        z=float(key('ra'))*15;delta=float(key('dec'));u=key('desig')
        sep=3600*np.hypot((z-ra)*np.cos(np.deg2rad(dec)),delta-dec)
        if sep>20 or u!=(d/'asas_id.txt').read_text():continue
        for line in b.splitlines()[1:]:
            a=line.split()
            if 'HJD' in a:j=1 if ap==-1 else a.index('MAG_'+str(ap))-1
            if len(a)!=13 or a[11] not in ['A','B']:continue
            v=float(a[j]);e=float(a[j+5])
            if abs(v-float(r['gmag']))<3 and 0<e<.13:out.append([10+int(b.split()[0]),float(a[0])-7000,v,e])
    a=np.array(out)
    tm=Time(a[:,1]+2457000,format='jd',scale='utc')
    sun=get_body_barycentric('sun',tm).xyz.to_value('au')
    n=SkyCoord(ra,dec,unit='deg').cartesian.xyz.value
    a[:,1]=tm.tdb.jd-2457000+n@sun*499.005/86400
    rows=list(a)
    if tic!='182835633':
        path=C/'obs'/('a'+{'136272989':'130942361','412318976':'146152820'}[tic]+'.csv')
        with open(path) as h:
            names=[]
            for a in csv.DictReader(v for v in h if not v.startswith('#')):
                if a['detected']=='1' and a['quality']=='0' and 0<float(a['mag_err'])<.08:
                    key=a['band']+a['camera']
                    if key not in names:names.append(key)
                    rows.append([(20 if a['band']=='V' else 30)+names.index(key),float(a['bjd'])-2457000,float(a['mag']),float(a['mag_err'])])
    with open(C/'tri'/(s+'.csv')) as h:
        a=np.array([[40,float(r['g_obs_time']),float(r['g_mag']),1.086/float(r['g_flux_over_error'])] for r in csv.DictReader(h) if int(r['g_n_obs'] or 0)>=5 and float(r['g_flux_over_error'] or 0)>20 and r['g_mag']])
    a[:,1]=Time(a[:,1]+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
    rows.extend(a)
    rows=np.array(rows);out=[]
    for k in np.unique(rows[:,0]):
        v=rows[rows[:,0]==k].copy()
        if len(v)<30:continue
        v[:,2]=10**(-.4*(v[:,2]-np.median(v[:,2])))
        # keep individual ingress and egress samples, downweight repeat exposures on the same night
        days=np.rint(v[:,1])
        v[:,3]=np.maximum(v[:,3],{1:.022,2:.012,3:.012,4:.0035}[k//10])*np.sqrt(np.unique(days,return_counts=True)[1][np.unique(days,return_inverse=True)[1]])
        out.extend(v)
    return np.array(out)
def tess(tic,ap=1):
    rows=[]
    for a in csv.DictReader(open('other_'+tic+'_sectors.csv')):
        if int(a['ap'])!=ap:continue
        j=int(a['dip'])
        rows.append([100+int(a['sec']),j,float(a['t']),float(a['dt']),np.hypot(float(a['et']),.23),0])
    return np.array(rows)
def template(tic,s,j):
    p,ep,w=props(s)
    a=tess(tic)
    parts=[]
    for file in sorted((Path('cache/tri')/tic).glob('*qlp*fits')):
        sec=int(re.search('s([0-9]{4})-',file.name)[1])
        z=a[(a[:,0]==100+sec)&(a[:,1]==j)]
        if not len(z):continue
        for i,col,t,y,c in curves(file,sec,'qlp',True):
            if i!=1 or c>.004:continue
            x=abs(((t-ep[j]-z[0,3]/1440+p/2)%p)-p/2)/p
            base=np.median(y[(x>.195)&(x<.215)])
            dep=base-np.median(y[x<.006])
            parts.extend(np.c_[x,(base-y)/dep])
    x,y=np.array(parts).T
    grid=np.linspace(0,.22,181)
    val=gaussian_filter1d([np.median(y[abs(x-g)<.0025]) for g in grid],1.2)
    val=np.minimum.accumulate(val);val/=val[0]
    return PchipInterpolator(grid,val)
def extract(tic,s,ap=-1):
    p,ep,w=props(s)
    rows=[];a=phot(tic,s,ap)
    for j in [0,1]:
        fn=template(tic,s,j)
        if j==1 and tic!='182835633':continue
        for camera in np.unique(a[:,0]):
            k,t,y,e=a[a[:,0]==camera].T
            x=((t-ep[j]+p/2)%p-p/2)/p
            keep=abs(x)<.203
            t,y,e,x=[v[keep] for v in (t,y,e,x)]
            if len(t)<10:continue
            def resid(q):
                c,d,m,width,lag=q
                return np.r_[(c+m*x**2-d*fn(np.minimum(.22,abs((x-lag)/width)))-y)/e,(width-1)/.045,m/2]
            # starting epoch offsets from the lowest flux instances, multiple seeds
            z=[]
            for lag in [-.04,0,.04]:
                f=least_squares(resid,[1,.55,0,1,lag],bounds=([.65,.1,-5,.8,-.095],[1.55,1.3,5,1.2,.095]),x_scale='jac',loss='soft_l1',f_scale=2)
                if f.success:z.append(f)
            if not z:err(tic,'ground fit',f'camera {camera} dip {j} no convergence');continue
            f=min(z,key=lambda f:f.cost);c,d,m,width,lag=f.x
            # invert monotone template
            grid=np.linspace(0,.19,2000);h=(c+m*x*x-y)/d
            u=np.interp(h,fn(grid)[::-1],grid[::-1])
            v=x-np.sign(x-lag)*u*width
            grad=np.maximum(abs(fn.derivative()(u))*d,1.e-4)
            se=np.hypot(p*1440*width*e/grad,1.2)
            sel=(h>.09)&(h<.91)&(abs(v-lag)<.043)&(se<30)&(abs(x-lag)>.011)
            if ap==-1:print(tic,j,int(camera),len(t),sum(sel),np.round([d,width,lag*p*1440,mad(f.fun)],3),flush=True)
            for i in np.flatnonzero(sel):rows.append([camera,j,t[i],v[i]*p*1440,se[i],np.sign(x[i]-lag)])
    return np.array(rows)
if __name__=='__main__':
    for tic,s in stars.items():
        P=next(float(r['period']) for r in csv.DictReader(open(L/'two_body_orbit.csv')) if r['source_id']==s and r['solution_type']=='Orbital')
        q,c=position(s,P,False)
        np.savetxt('other_'+tic+'_orbit.csv',np.r_[q,c])
        for ap in [-1,2]:
            a=extract(tic,s,ap)
            np.savetxt('other_'+tic+'_'+str(ap)+'.csv',np.r_[a,tess(tic)],delimiter=',',header='camera,dip,t,oc_min,se,side')
