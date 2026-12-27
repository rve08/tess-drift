from astropy.io import fits
from astropy.wcs import WCS
import numpy as np, glob
ra,dec=114.797556102384,-1.87146847967556
for sec in [7,34,88,111]:
    h=fits.open(f"cache/odd_eclipses/tesscut/s{sec:04d}.fits")
    d=h[1].data
    img=np.nanmedian(np.asarray(d["FLUX"],float),axis=0)
    w=WCS(h[2].header); x,y=w.all_world2pix([[ra,dec]],0)[0]
    yy,xx=np.mgrid[0:11,0:11]; rr=np.sqrt((xx-x)**2+(yy-y)**2)
    # centroid inside r<2.3 around wcs center, background = annulus median per pixel
    v=img-np.median(img[(rr>=4.5)&(rr<=6.5)])
    m=rr<2.3
    cx=(v[m]*xx[m]).sum()/v[m].sum(); cy=(v[m]*yy[m]).sum()/v[m].sum()
    print("S",sec,"wcs",round(x,3),round(y,3),"centroid r<2.3",round(cx,3),round(cy,3),"offset",round(cx-x,3),round(cy-y,3))
    print("  max pixel in r<2.5:", np.unravel_index(np.argmax(np.where(rr<2.5,v,-1)), v.shape), round(v[rr<2.5].max(),1))
    print("  r1.5 pixels:", int((rr<=1.5).sum()), " r2.5:", int((rr<=2.5).sum()))
    print(np.round(v).astype(int))
