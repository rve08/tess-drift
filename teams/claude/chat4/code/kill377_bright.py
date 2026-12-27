# raw brightness of the target in the same aperture, sector by sector, relative to comparison: neighbours as well; full-frame cutouts only (one kind of data)
import numpy as np,glob,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from phot import RA,DE,P,T0
for R in (2.0,1.5,2.8):
    o=[]
    for s in (17,18,24,57,58,77,78,84,85):
        h=fits.open(glob.glob(f'ffi/tess-s{s:04d}-*')[0]); d=h[1].data; ok=(d['QUALITY']&(1|2|4|8|16|32|128|512|1024|2048|4096|8192|16384))==0; F=d['FLUX'][ok].astype(float); t=d['TIME'][ok]; w=WCS(h[2].header); x,y=w.all_world2pix(RA,DE,0); yy,xx=np.indices(F.shape[1:]); W=np.zeros(F.shape[1:]); g=(np.arange(10)+.5)/10-.5
        for a in g:
            for b in g: W+=np.hypot(xx+a-x,yy+b-y)<R
        W/=100; ph=((t-T0)/P+.5)%1-.5; r=np.hypot(xx-x,yy-y); M=np.nanmedian(F,0); ob=r>4.2; bg=ob&(M<=np.nanpercentile(M[ob],35)); L=(F*W).sum((1,2))-np.nanmedian(F[:,bg],1)*W.sum(); o.append((s,h[2].header.get('CAMERA',0),np.nanmedian(L[np.abs(ph)>.1]),np.nanmedian(F[:,bg])))
    o=np.array(o,float); v=dict(zip(o[:,0],o[:,2])); print('R',R,'e/s:',{int(k):round(z) for k,z in v.items()},'| same chip: 57/17 %.3f, 84/17 %.3f, 58/18 %.3f, 85/18 %.3f, 78/24 %.3f'%(v[57]/v[17],v[84]/v[17],v[58]/v[18],v[85]/v[18],v[78]/v[24]))
