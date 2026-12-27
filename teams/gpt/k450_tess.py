from tri_get import *
from astropy.io import fits
import numpy as np
from scipy.optimize import least_squares
tic='450662599'
def mad(x):return 1.4826*np.median(abs(x-np.median(x)))
def fit(t,y,c,ep):
    i=abs(t-ep)<.38
    if sum(i)<15 or sum(i&(abs(t-ep)<.065))<3 or min(sum(i&(t<ep-.16)),sum(i&(t>ep+.16)))<2:return
    t=t[i]-ep;y=y[i]
    norm=np.median(y[abs(t)>.18]);y=y/norm
    s=max(.0006,mad(np.diff(y[abs(t)>.18]))*.707)
    tt=t[:,None]+c*np.linspace(-.45,.45,10)
    def err(z):
        dt,w,d,h,b,m=z
        return b+m*t-d*np.exp(-np.log(2)*abs(2*(tt-dt)/w)**h).mean(axis=1)-y
    z=least_squares(err,[0,.15,.13,2.4,1,0],bounds=([-.10,.04,.015,1.3,.8,-.4],[.10,.33,.6,10,1.2,.4]),loss='soft_l1',f_scale=s*1.6)
    if not z.success or np.any(z.active_mask):return False
    dt,w,d,h,b,m=z.x
    u=np.sqrt(np.diag(np.linalg.pinv(z.jac.T@z.jac)))*max(s,mad(z.fun))
    # Measured separation of half-depth crossings by local linear interpolation
    f=(b+m*t-y)/d
    cross=[]
    for a in [-1,1]:
        x=a*(t-dt)
        ok=(abs(x-w*.5)<max(.020,c*1.65))
        if sum(ok)<2 or np.ptp(f[ok])<.12:break
        cross.append(np.polyfit(f[ok]-.5,x[ok],1)[1])
    return [ep+dt,w,d/b,h,u[1],sum(cross) if len(cross)==2 else np.nan,mad(z.fun),norm]
def run():
    rows=[]
    for k,file,v in products(tic):
        sec=k[1];d=fits.getdata(file,1);t=d.TIME.astype(float);c=np.nanmedian(np.diff(t))
        if sec in [99,100,101]:
            from repair_qlp import corrected
            t=corrected(file,sec,d)
        base='DET_FLUX' if 'DET_FLUX' in d.names else 'KSPSAP_FLUX'
        for ap,col in zip(['standard','small','large','raw'],[base,base+'_SML',base+'_LAG','SAP_FLUX']):
            y=d[col].astype(float);ok=np.isfinite(t+y)&(d.QUALITY==0)&(y>0)
            for pair,zero in enumerate([1603.421,1601.39]):
                for n in range(round((t[ok].min()-zero)/4.06245),round((t[ok].max()-zero)/4.06245)+1):
                    r=fit(t[ok],y[ok],c,zero+n*4.06245)
                    if r:rows.append([sec,ap,pair,n,*r])
                    if r is False:
                        with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([tic,'',sec,'450 QLP',f'{ap} {pair} {n} boundary or fit failure'])
        with open('k450_events.csv','w',newline='') as f:
            w=csv.writer(f);w.writerow('sec ap pair cycle time width depth shape ew cross noise continuum'.split());w.writerows(rows)
        print(sec,len(rows),flush=True)
def summary():
    d=np.genfromtxt('k450_events.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
    o=[];ephem=[]
    for ap in ['standard','small','large','raw']:
        for j in [0,1]:
            a=d[(d['ap']==ap)&(d['pair']==j)]
            p,t0=np.polyfit(a['cycle'],a['time'],1)
            if ap=='standard':
                print('ephem',j,t0,p,mad(a['time']-p*a['cycle']-t0))
                ephem.append((t0,p,np.median(a['width']),np.median(a['shape'])))
            rows=[]
            for sec in np.unique(a['sec']):
                m=a[a['sec']==sec]
                s=max(mad(m['width']),np.median(m['ew']))*1440/np.sqrt(len(m))
                r=[sec,len(m),np.mean(m['time']),np.median(m['width'])*1440,s,np.median(m['depth']),np.median(m['shape']),np.nanmedian(m['cross'])*1440]
                o.append([ap,j,*r]);rows.append(r)
            b=np.array(rows)
            x=(b[:,2]-1600)/365.25
            X=np.c_[np.ones(len(x)),x]
            print(ap,j)
            for ind in [3,7]:
                y=b[:,ind];coef=np.linalg.lstsq(X,y,rcond=None)[0];rr=y-X@coef
                err=np.sqrt(np.linalg.pinv(X.T@X)[1,1]*max(np.sum(rr**2)/(len(y)-2),np.mean(b[:,4]**2)))
                print('slope err',np.round([coef[1],err,y[-1]-y[0]],3))
            if ap=='standard':print(np.round(b[:,[0,1,3,4,5,6,7]],3))
    np.savetxt('k450_clock.csv',ephem,delimiter=',')
    with open('k450_sectors.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('ap pair sec n btjd FWHM_min err_min depth shape crossings_min'.split());w.writerows(o)
if __name__=='__main__':
    if len(sys.argv)==1:run()
    summary()
