import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
P,T0=3.16320079,1494.186042
ra,dec=114.79744120531892,-1.8714502105018038
for sec in [7,34,88,111]:
    h=fits.open(f"cache/odd_eclipses/tesscut/s{sec:04d}.fits"); d=h[1].data; t=np.asarray(d["TIME"],float); q=np.asarray(d["QUALITY"]).astype(np.int64); fl=np.asarray(d["FLUX"],float)
    x,y=WCS(h[2].header).all_world2pix([[ra,dec]],0)[0]
    ph=((t-T0)/P)%1; d0=np.minimum(ph,1-ph); good=q==0
    inp=good&(d0<0.012); oot=good&(d0>0.10)&(d0<0.35)
    di=np.median(fl[inp],axis=0)-np.median(fl[oot],axis=0)
    yy,xx=np.mgrid[0:11,0:11]; rr=np.sqrt((xx-x)**2+(yy-y)**2); m=rr<3.0
    w=np.where(m & (di<0),-di,0.0)
    cx=(w*xx).sum()/w.sum(); cy=(w*yy).sum()/w.sum()
    print("S",sec,"target",round(x,2),round(y,2),"deficit centroid",round(cx,2),round(cy,2),"offset_px",round(cx-x,2),round(cy-y,2),"as",round((cx-x)*21,1),round((cy-y)*21,1),"max deficit",round(-di[m].min()),"sum",round(w.sum()))
    k=np.unravel_index(np.argmin(np.where(m,di,1)),di.shape); print("   max deficit pixel",k,"sep",round(np.hypot(k[1]-x,k[0]-y),2),"px; values near target:",np.round(di[4:8,4:8],0).astype(int))
    # aperture fraction of deficit
    ap=rr<=1.5; ap2=rr<=2.5
    print("   deficit in r1.5",round((-di[ap]).sum()),"r2.5",round((-di[ap2]).sum()),"r3",round(w.sum()))
