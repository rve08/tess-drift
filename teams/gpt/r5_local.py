"""Cross-check differential signals by fitting a separate baseline to each eclipse in raw SAP."""
from r5_time import *
from measure import event,average
from r5_orbit import combined
def local(tic,s,t,y,k,source):
    d=diag[tic];p=float(d['period']);w=float(d[k+'_hwhm'])*p
    epoch=float(d[k]);expo=float(d[k+'_exponent']);depth=float(d[k+'_depth'])
    err=np.full_like(t,max(1e-5,mad(np.diff(y))/np.sqrt(2)))
    hits=[]
    for n in range(int(np.ceil((t[0]-epoch)/p)),int((t[-1]-epoch)/p)+1):
        a=event(t,y,err,epoch+n*p,w,expo,3.6*w,depth)
        if a:hits.append((n,*a))
    r=average(hits,p)
    shifts=[(b-epoch-a*p)*86400 for a,b,_ in hits]
    old=next(r for r in combined(tic) if r['type']==k and r['sector']==s)
    return dict(tic=tic,sector=s,type=k,source=source,n=r['n_eclipses'],oc=(r['time_btjd']-epoch-r['cycle']*p)*86400,
        err=r['err_seconds'],old=old['oc'],median=np.median(shifts),scatter=mad(shifts))
def test(tic):
    rows=[]
    for key in sorted(paths):
        star,s,prod=key
        if tic!=star or prod!='spoc':continue
        t,y,cad,c=light(key,'SAP_FLUX')
        for k in 'ps':rows.append(local(tic,s,t,y,k,'SAP'))
        if tic==ids[1] and s in [25,26]:
            t2,y2,_,_=light(key)
            with fits.open(paths[key]) as h:
                v=h[1].data;ok=(v['QUALITY']==0)&np.isfinite(v['SAP_FLUX']+v['TIME'])
                bg=v['SAP_BKG'][ok]
            print('S',s,'range raw',np.percentile(y,[1,99]),'corr',np.corrcoef(bg,y)[0,1],'pdc',np.percentile(y2,[1,99]))
        if (tic,s,'tp') in paths:
            from astropy.wcs import WCS
            with fits.open(paths[tic,s,'tp']) as h:
                a=h[2].header;target=np.array([a['CRPIX1']-1,a['CRPIX2']-1])
                v=h[1].data;ok=(v['QUALITY']==0)&np.isfinite(v['TIME'])
                t=v['TIME'][ok];img=np.nan_to_num(v['FLUX'][ok].astype(float))
                yy,xx=np.indices(img[0].shape)
                f=img[:,np.hypot(xx-target[0],yy-target[1])<=1].sum(axis=1)
            for k in 'ps':rows.append(local(tic,s,t,f/np.median(f),k,'core'))
    for src in ['SAP','core']:
        for k in 'ps':
            b=[r for r in rows if r['source']==src and r['type']==k]
            x=np.array([r['oc'] for r in b]);y=np.array([r['old'] for r in b])
            print(tic,src,k,'r',np.corrcoef(x,y)[0,1],'delta',np.round([min(x-y),max(x-y),mad(x-y)],2))
    save('r5_local_'+tic+'.csv',rows)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:list(pool.map(test,ids))
