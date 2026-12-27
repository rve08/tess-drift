import os, sys
import numpy as np, pandas as pd
TEAM = os.path.abspath('teams/deepseek4')
sys.path.insert(0, os.path.join(TEAM, 'pylibs'))
from astropy.io import fits
from astropy.wcs import WCS
info = pd.read_csv(os.path.join(TEAM, 'unsearched_ranked.csv'), dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info.set_index('tic')
events = [
 ('441738417', 54, 2785.958889, 23.832683/24, '441738417_s054.fits'),
 ('441738417', 86, 3649.310318, 17.498699/24, '441738417_s086.fits'),
 ('387107961', 104, 4201.551088, 8.006517/24, '387107961_s104.fits'),
 ('387107961', 104, 4202.388271, 7.361986/24, '387107961_s104.fits'),
 ('170185718', 81, 3508.622447, 8.328777/24, '170185718_s081_tesscut.fits'),
 ('176615103', 6, 1475.432591, 22.000971/24, '176615103_s006_tesscut.fits'),
 ('187261476', 59, 2917.717942, 17.328775/24, '187261476_s059.fits'),
 ('289335451', 88, 3707.118937, 21.664715/24, '289335451_s088_tesscut.fits'),
 ('430002604', 56, 2843.361060, 13.168621/24, '430002604_s056_tesscut.fits'),
 ('431878376', 88, 3691.958794, 34.057292/24, '431878376_s088_tesscut.fits'),
]
for tic, sec, tc, L, fn in events:
    h = fits.open(os.path.join(TEAM, 'cache/tpf', fn))
    d = h[1].data
    t = np.asarray(d['TIME'], float); flux = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY']).astype(np.int64)
    good = np.isfinite(t) & np.all(np.isfinite(flux), axis=(1,2)) & ((q & ~4096)==0) & (np.sum(flux, axis=(1,2))>0)
    ind = good & (abs(t-tc) < 0.42*L)
    out = good & (abs(t-tc) > 1.0*L) & (abs(t-tc) < 4.0)
    if out.sum()<20: out=good & (abs(t-tc)>1.0*L)
    mi=np.median(flux[ind],axis=0); mo=np.median(flux[out],axis=0)
    rel=(mi-mo)/np.maximum(mo,1e-6)
    w=WCS(h[2].header); ra,dec=float(info.loc[tic,'ra']),float(info.loc[tic,'dec'])
    xt,yt=w.world_to_pixel_values(ra,dec); xt=float(np.asarray(xt).ravel()[0]); yt=float(np.asarray(yt).ravel()[0])
    # most negative rel pixel
    ky,kx=np.unravel_index(np.argmin(rel), rel.shape)
    # light curve sum around the target: 3x3 and all
    sumtar=np.sum(flux[:, int(round(yt))-1:int(round(yt))+2, int(round(xt))-1:int(round(xt))+2],axis=(1,2))
    sumall=np.sum(flux,axis=(1,2))
    print('%s s%03d t%.2f  target(%.2f,%.2f): rel target %.4f, median 3x3 rel %.4f; most negative rel %.4f at (%d,%d) dist %.2f px; light dip target3x3 %.4f all %.4f' % (
        tic,sec,tc,xt,yt,rel[int(round(yt)),int(round(xt))], np.median(rel[int(round(yt))-1:int(round(yt))+2,int(round(xt))-1:int(round(xt))+2]),
        rel[ky,kx], kx,ky,np.hypot(kx-xt,ky-yt), np.median(sumtar[ind])/np.median(sumtar[out])-1, np.median(sumall[ind])/np.median(sumall[out])-1))
    h.close()
