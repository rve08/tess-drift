from tight_lc import *
from astropy.io import fits
from astropy.wcs import WCS
def pixel(i,file):
 r=stars[i];s=r['source_id'];p=1/num(r,'inner_freq')
 with fits.open(file) as h:
    a=h[1].data;t=a.TIME.astype(float);m=a.FLUX.astype(float)
    px,py=WCS(h[2].header).all_world2pix(num(r,'ra_g'),num(r,'dec_g'),0)
    Y,X=np.indices(m.shape[1:]);R=np.hypot(X-px,Y-py)
    good=(a.QUALITY==0)&np.isfinite(t)&np.isfinite(m).all(axis=(1,2))
    t=t[good];m=m[good]
 ref=np.median(m,axis=0);sky=(R>3)&(ref<np.percentile(ref,55))
 m-=np.median(m[:,sky],axis=1)[:,None,None]
 y=m[:,R<1.46].sum(axis=1)
 x=(t%p/p*48).astype(int)
 f=np.array([np.median(y[x==b]) for b in range(48)])
 delta=(x-np.nanargmin(f)+24)%48-24
 outside=(abs(delta)>=6)&(abs(delta)<13)
 inside=abs(delta)<=1
 diff=np.median(m[outside],axis=0)-np.median(m[inside],axis=0)
 bg=mad(diff[R>3]);w=np.maximum(diff-bg*2,0)*(R<2.8)
 dx=(w*(X-px)).sum()/w.sum();dy=(w*(Y-py)).sum()/w.sum()
 return dict(i=i,tic=info[s]['tic'],sector=file.stem.split('_')[1],dx=dx,dy=dy,offset=np.hypot(dx,dy),peak_snr=diff.max()/bg,depth=diff[R<1.46].sum()/np.median(y[outside]),peak_dist=R.flat[np.argmax(diff)])
if __name__=='__main__':
 out=[]
 for arg in sys.argv[1:]:
    i=int(arg);s=stars[i]['source_id']
    for f in D.glob(s+'_*.zip'):
        try:out.append(pixel(i,f))
        except Exception as e:fail(s,'pixel71',e)
 lc.save('tight_pixels.csv',out)
