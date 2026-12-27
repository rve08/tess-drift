from pathlib import Path
import numpy as np,csv
from scipy.optimize import least_squares
from astropy.io import fits
from astropy.time import Time
D=Path('../deepseek/cache')
pre='fresh_idea_1855731952724491520_'
orb,eb,alt=list(csv.DictReader(open(D/(pre+'orbit.csv'))))
p=float(eb['period'])
def tdb(t):return Time(2455197.5+t,format='jd',scale='tcb').tdb.jd-2457000
def outer(t,ref=936.875,r=orb):
    P,e,dt,w,i,node,a=[float(r[k]) for k in ['period','eccentricity','t_periastron','arg_periastron','inclination','pos_ascending_node','semi_major_axis']]
    M=2*np.pi*(t-ref-dt)/P;E=M.copy()
    for _ in range(10):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    w,i,node=np.radians([w,i,node])
    x=np.cos(E)-e;y=np.sqrt(1-e*e)*np.sin(E)
    u=x*np.cos(w)-y*np.sin(w);v=x*np.sin(w)+y*np.cos(w)
    return x,y,a*(u*np.sin(node)+v*np.cos(i)*np.cos(node)),a*(u*np.cos(node)-v*np.cos(i)*np.sin(node)),v*np.sin(i)
def light():
    for path in sorted((D/'fresh_idea_tic291').glob('*lc.fits')):
        with fits.open(path) as f:
            a=f[1].data
            t=a['TIME'].astype(float);v=a['PDCSAP_FLUX'].astype(float)
            ok=np.isfinite(t+v)&(a['QUALITY']==0)
            yield f[0].header['SECTOR'],t[ok],v[ok]/np.median(v[ok])
def fit():
    out=[];ref=None
    for s,t,y in light():
        if ref is None:ref=t[np.argmin(y)]
        x=(t-ref+p/2)%p-p/2
        for sec in (0,1):
            u=(x-sec*p/2+p/2)%p-p/2
            j=abs(u)<.23
            def resid(q):
                c,w,d,exp,a,b,h=q
                return a+b*u[j]+h*u[j]**2-d*np.exp(-np.log(2)*abs((u[j]-c)/w)**exp)-y[j]
            f=least_squares(resid,[0,.08,1-y[j].min(),3,1,0,0],loss='soft_l1',f_scale=.0005,bounds=([-.07,.01,0,1,.95,-.1,-.5],[.07,.15,.8,10,1.05,.1,.5]))
            c,w,d,exp,*_=f.x
            # Refit single eclipses allowing their own linear local backgrounds
            cyc=np.rint((t-ref-sec*p/2)/p)
            times=[]
            for n in np.unique(cyc[j]):
                l=j&(cyc==n)
                if min(sum(l&(u<c-.04)),sum(l&(u>c+.04)))<25 or sum(l&(abs(u-c)<.06))<25:continue
                h=u[l]
                def fun(q):
                    m,a,b,d=q
                    return a+b*h-d*np.exp(-np.log(2)*abs((h-m)/w)**exp)-y[l]
                q=least_squares(fun,[c,1,0,d],loss='soft_l1',f_scale=.0005)
                if q.success:times.append((n+sec/2,ref+(n+sec/2)*p+q.x[0]))
            if not times:continue
            n,tim=np.mean(times,axis=0)
            scatter=np.std([v-k*p for k,v in times])*86400
            out.append((s,sec,n,tim,d,w,scatter,len(times)))
    return np.array(out)
if __name__=='__main__':
    a=fit()
    np.savetxt('tilt_times.csv',a,delimiter=',',header='sector,secondary,cycle,btjd,depth,hwhm,scatter_sec,count')
    s,sec,n,t,d,w,err,count=a.T
    z=outer(t)[-1]
    for j in [sec==0,sec==1,t>0]:
        X=np.c_[np.ones(len(n)),n,sec]
        if j.sum()<len(t):X=X[:,:2]
        r=t-n*p
        proj=lambda A:A[j]-X[j]@np.linalg.lstsq(X[j],A[j],rcond=None)[0]
        u=proj(z);v=proj(r)*86400;K=u@v/(u@u)
        print('K sec',K,'observed',np.round(v,1),'unit',np.round(u,3),'res',np.round(v-K*u,2))
    print(np.round(a,6))
