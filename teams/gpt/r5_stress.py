"""Timing sensitivity to detrending, spot modulation, aperture and shared sector errors."""
from r5_time import *
from r5_orbit import combined,Fit
def test(tic):
    rows=[];d=diag[tic];p=float(d['period'])
    a=combined(tic)
    for r in a:
        s=r['sector'];k=r['type'];key=(tic,s,r['source'])
        t,y,cad,col=light(key)
        ta,ya,_,_=light(key,'SAP_FLUX')
        raw=sector(tic,ta,ya,cad,k)
        f=sector(tic,t,y,cad,k)
        cubic=sector(tic,t,y,cad,k,3,4.2)
        narrow=sector(tic,t,y,cad,k,1,2.2)
        ph=((t-float(d['p'])-r['oc']/86400)/p)%1
        high=np.median(y[abs(ph-.25)<.055]);low=np.median(y[abs(ph-.75)<.055])
        x=((t-float(d[k]))/p+.5)%1-.5
        from scipy.stats import binned_statistic
        # Bisectors at two depths from binned data with shoulders interpolated linearly.
        half=float(d[k+'_hwhm'])
        centers=np.arange(-2.8,2.801,.055)
        prof=binned_statistic(x/half,y,statistic='median',bins=np.r_[centers-.0275,centers[-1]+.0275])[0]
        ok=np.isfinite(prof)
        z=np.interp(centers,centers[ok],prof[ok])
        z-=np.polyval(np.polyfit(centers[abs(centers)>2.1],z[abs(centers)>2.1],1),centers)
        from scipy.ndimage import gaussian_filter1d
        z=gaussian_filter1d(z,1.2)
        def bis(frac):
            v=z-frac*z.min()
            i,j=np.flatnonzero(v<0)[[0,-1]]
            if i==0 or j+1>=len(v):return np.nan
            def limb(q,b):return centers[q]-(centers[b]-centers[q])*v[q]/(v[b]-v[q])
            return (limb(i,i-1)+limb(j,j+1))/2*half*p*86400
        rows.append(dict(**r,sap=raw['oc'],fold=f['oc'],cubic=cubic['oc'],narrow=narrow['oc'],b30=bis(.3),b70=bis(.7),
              depth=f['depth'],sap_depth=raw['depth'],width=f['width'],exponent=f['expo'],asym=1000*(high-low)))
    save('r5_shape_'+tic+'.csv',rows)
def summary(tic):
    a=read('r5_shape_'+tic+'.csv')
    for k in 'ps':
        b=[r for r in a if r['type']==k]
        def vec(key):return np.array([float(r[key]) for r in b])
        y=vec('oc');dt=vec('t');dt=(dt-dt.mean())/1000
        print(tic,k,'sens (key,r,med,scaled MAD,span)')
        for key in ['sap','fold','narrow','cubic','b30','b70','depth','sap_depth','width','asym']:
            v=vec(key)
            print(key,np.round([np.corrcoef(y,v)[0,1],np.median(v-y),mad(v-y),np.ptp(v)],4))
        m=Fit(tic,[r for r in combined(tic) if r['type']==k])
        q=read('r5_fits_'+tic+'.csv')[0]
        E=kepler(TAU*(vec('t')-float(q['Tperi_btjd']))/float(q['P_d']),float(q['e']))
        Z=np.column_stack([np.ones(len(y)),dt,vec('depth'),vec('width'),vec('asym'),vec('sap_depth')])
        def cost(X):
            B=X*m.w[:,None];u=y*m.w
            return np.linalg.norm(u-B@np.linalg.lstsq(B,u,rcond=None)[0])**2
        print('shape chi',cost(Z),cost(np.column_stack([Z,np.cos(E),np.sin(E)])))
def clock():
    allrows=times+[]
    tt=read('times.csv')+read('times_extended.csv')
    controls=[]
    for tic in set(r['tic'] for r in tt)-set(ids):
        x=[r for r in tt if r['tic']==tic and r['type']=='p']
        if len(x)<7:continue
        y=np.array([float(r['oc_seconds']) for r in x])
        if mad(y)>40 or np.median([float(r['err_seconds']) for r in x])>30:continue
        controls.extend(x)
    rows=[]
    for r in times:
        if r['type']!='p':continue
        v=np.array([float(q['oc_seconds']) for q in controls if r['sector']==q['sector']])
        rows.append(dict(tic=r['tic'],sector=r['sector'],n=len(v),median=np.median(v),scale=mad(v),oc=r['oc_seconds']))
    save('r5_clock.csv',rows)
    print('clock',min(r['n'] for r in rows),max(abs(r['median']) for r in rows))
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:list(pool.map(test,ids))
    for tic in ids:summary(tic)
    clock()
