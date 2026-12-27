from laps68_lc import *
def epoch(r,u):
    p=num(r,'period');e=num(r,'eccentricity')
    v=np.deg2rad(u-num(r,'arg_periastron'))
    E=2*np.arctan2(np.sqrt(1-e)*np.sin(v/2),np.sqrt(1+e)*np.cos(v/2))
    return 936.875+num(r,'t_periastron')+p*(E-e*np.sin(E))/(2*np.pi)
def eventscheck(i):
    t,y,raw,k,det=load(i);r=stars[i];f=1/num(r,'frequency');n=num(r,'period')
    if i==46:
        sel=k!=101;t,y,raw,k=[v[sel] for v in [t,y,raw,k]]
    ev=np.loadtxt(D/f'events{i}.txt',ndmin=2)
    print(i, info[r['source_id']]['tic'],'p',round(f,6),round(n,6),'fold',np.round([fold(t,a,p) for a in [y,raw] for p in (f,n)],3))
    if len(ev):
        v=ev[ev[:,1].argsort()[::-1][:12]]
        for u in [90,270]:
            z=epoch(r,u)
            print(u,'O-C',np.round((v[:,0]-z+n/2)%n-n/2,3)[:8])
    if i in (0,5,7,8,12,19,28,31,41,46,48,53,59):
        for arr in [y,raw]:
            a=LombScargle(t,arr)
            x=a.autopower(minimum_frequency=.02,maximum_frequency=10,samples_per_peak=4)
            peaks=find_peaks(x[1],distance=max(2,int(.001*np.ptp(t)*4)))[0]
            idx=peaks[np.argsort(-x[1][peaks])[:3]]
            print('LS',np.round(1/x[0][idx],6),np.round(x[1][idx],3))
        print('orbital coverage',[(u,round(float(min(abs((t-epoch(r,u)+n/2)%n-n/2))),2)) for u in [90,270]])
def residual(i):
    r=stars[i];t,y,raw,k,det=load(i)
    p=1/num(r,'frequency');n=num(r,'period')
    if i==46:
        sel=k!=101;t,y,raw,k=[v[sel] for v in [t,y,raw,k]]
    # Per-sector robust fold, retaining unusual single eclipses.
    z=y.copy()
    for sec in np.unique(k):
        j=k==sec;b=min(int(j.sum()/4),int(180*p),500)
        u=t[j]%p/p;order=u.argsort()
        a=y[j];count=max(3,int(j.sum()/b)//2*2+1)
        trend=median_filter(a[order],count,mode='wrap')
        a[order]-=trend;z[j]=a
    val=[]
    for sec in np.unique(k):
        j=k==sec
        if sum(j)<40:continue
        cad=np.median(np.diff(t[j]))
        sm=median_filter(z[j],max(3,int(.07/cad)//2*2+1))
        m=sm.argmin()
        val.append((float(sm[m]),float(t[j][m]),int(sec)))
    val.sort()
    return dict(i=i,tic=info[r['source_id']]['tic'],rawcv=fold(t,raw,p),ebcv=fold(t,y,p),nss_after=fold(t,z,n),peak_loss=-val[0][0],peak_t=val[0][1],second=-val[1][0] if len(val)>1 else 0)
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        for i in sys.argv[1:]:eventscheck(int(i))
    else:save('laps68_residuals.csv',[residual(i) for i in range(60) if (D/f'lc{i}.npy').exists()])
