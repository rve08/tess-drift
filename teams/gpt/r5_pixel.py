"""Difference image using per-eclipse shoulders. Fit the variable source in TPF WCS."""
from r5_time import *
from r5_orbit import combined
from astropy.wcs import WCS
def fit(img):
    y,x=np.indices(img.shape)
    iy,ix=np.unravel_index(np.nanargmax(img),img.shape)
    def fun(z):
        a,b,s,h,c,f,l=z
        u=(x-a)/s;v=(y-b)/h
        return (l+f*np.exp(-.5*(u*u+v*v+2*c*u*v))-img/np.nanmax(img)).ravel()
    sol=least_squares(fun,[ix,iy,.8,.8,0,1,0],bounds=([ix-1.6,iy-1.6,.32,.32,-.8,0,-.2],[ix+1.6,iy+1.6,2.,2.,.8,4,.2]),loss='soft_l1',f_scale=.025)
    return sol.x[:2]
def run(key):
    tic,s,prod=key;d=diag[tic];p=float(d['period'])
    with fits.open(paths[key]) as h:
        dat=h[1].data;wcs=WCS(h[2].header,naxis=2)
        ap=(h[2].data&2)>0
        ok=(dat['QUALITY']==0)&np.isfinite(dat['TIME'])
        t=dat['TIME'][ok];img=dat['FLUX'][ok].astype(float)
        cad=round(np.nanmedian(np.diff(t))*86400)
    img=np.nan_to_num(img)
    row=[r for r in combined(tic) if r['sector']==s]
    sources=read(root/'dr4.csv')
    targets=['4642053159495176576','4642053159495176448'] if tic==ids[0] else ['572053398603065728','572053501680175104']
    def pos(k):
        a=next(r for r in sources if r['source_id']==k)
        return np.array(wcs.all_world2pix(float(a['ra']),float(a['dec']),0))
    pt,nb=map(pos,targets)
    out=[]
    for r in row:
        k=r['type'];ep=float(d[k])+r['oc']/86400
        n=np.rint((t-ep)/p)
        x=(t-ep-n*p)/p/float(d[k+'_hwhm'])
        diff=[];tops=[]
        for j in np.unique(n):
            sel=[(n==j)&(abs(x-z)<width) for z,width in zip([-2.6,0,2.6],[.6,.48,.6])]
            if min(sum(q) for q in sel)<3:continue
            l,b,h=[np.median(img[q],axis=0) for q in sel]
            diff.append((l+h)/2-b);tops.append((l+h)/2)
        delta=np.median(diff,axis=0);top=np.median(tops,axis=0)
        cen=fit(delta);y,xp=np.indices(ap.shape)
        rt=np.hypot(xp-pt[0],y-pt[1]);rn=np.hypot(xp-nb[0],y-nb[1])
        def depth(mask):return delta[mask].sum()/top[mask].sum()
        # Independent timing in pixels within one pixel of target position.
        f=img[:,rt<=1].sum(axis=1)
        rr=sector(tic,t,f/np.median(f),cad,k)
        out.append(dict(tic=tic,sector=s,type=k,n=len(diff),dx=cen[0]-pt[0],dy=cen[1]-pt[1],target=np.linalg.norm(cen-pt),neighbour=np.linalg.norm(cen-nb),
              separation=np.linalg.norm(pt-nb),ap_depth=depth(ap),target_depth=depth(rt<=1),neighbor_depth=depth(rn<=1),core_oc=rr['oc'],core_err=rr['err'],old=r['oc'],offset=rr['oc']-r['oc']))
        np.savez(root/f'diff_{tic}_{s}_{k}.npz',image=delta,reference=top,mask=ap,target=pt,neighbor=nb,center=cen)
    return out
if __name__=='__main__':
    rows=[]
    for key in sorted(paths):
        if key[2]=='tp':
            rows.extend(run(key))
            save('r5_pixels.csv',rows)
    for r in rows:print(r['tic'],r['sector'],r['type'],np.round([r[k] for k in ('target','neighbour','ap_depth','target_depth','neighbor_depth','core_oc','offset')],4))
