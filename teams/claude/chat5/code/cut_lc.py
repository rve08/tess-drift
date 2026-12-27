# light curve and depth map from TESScut files, own barycentre correction (Earth centre: good to about 1 s)
import sys,numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from astropy.coordinates import get_body_barycentric,SkyCoord
import astropy.units as u
def load(f,ra,de):
    h=fits.open(f);d=h[1].data;q=d['QUALITY']==0;T=d['TIME'][q].astype(float);tc=d['TIMECORR'][q].astype(float);F=d['FLUX'][q].astype(float);g=np.isfinite(T)&(np.nansum(F,(1,2))>0);T,tc,F=T[g],tc[g],F[g]
    jd=T-tc+2457000;e=get_body_barycentric('earth',Time(jd,format='jd',scale='tdb')).xyz.to(u.au).value;n=SkyCoord(ra*u.deg,de*u.deg).cartesian.xyz.value;own=(n@e)*499.0048/86400
    w=WCS(h[2].header);x,y=w.all_world2pix(ra,de,0);print(f,'n',len(T),'%.2f-%.2f'%(T[0],T[-1]),'cadence %.0f s'%(np.median(np.diff(T))*86400),'own minus file correction %.0f s'%(np.median(own-tc)*86400),'pixel',np.round((x,y),2));return T-tc+own,F,(float(x),float(y)),w
def clean(T,F,xy,rad=1.6):
    ny,nx=F.shape[1:];Y,X=np.mgrid[:ny,:nx];r=np.hypot(X-xy[0],Y-xy[1]);ap=r<rad;m=np.nanmedian(F,0);far=(r>3.5);dark=far&(m<np.nanpercentile(m[far],30));bg=np.nanmedian(F[:,dark],1);P=F-bg[:,None,None];return P[:,ap].sum(1),P,ap,bg
