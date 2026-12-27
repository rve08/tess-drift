"""Cross-match the TIC with the SAP masks, then locate the variable source."""
from r2_common import *
from astropy.io import fits
from astropy.wcs import WCS
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning,message='All-NaN slice encountered')

def centroid(image):
    diff=image-np.nanmedian(image)
    y,x=np.indices(diff.shape)
    iy,ix=np.unravel_index(np.nanargmax(diff),diff.shape)
    use=(x-ix)**2+(y-iy)**2<=2.6**2
    weight=np.where(use & np.isfinite(diff),np.maximum(0,diff),0.)
    return np.array([np.average(a,weights=weight) for a in [x,y]])

def locate(tic,j,o,kind):
    file=out/(o['obs_id']+'_tp.fits')
    if not file.exists():return None
    d=diag[tic]
    width=d[kind+'_hwhm']*d['period']
    if tic=='167692429':width=.080 if kind=='p' else .112
    with fits.open(file) as h:
        assert int(h[0].header['TICID'])==int(tic) and h[0].header['SECTOR']==j
        z=h[1].data
        t=z['TIME'];ok=(z['QUALITY']==0)&np.isfinite(t)
        im=z['FLUX']
        hdr=h[2].header
        wcs=WCS(hdr,naxis=2)
        target=wcs.all_world2pix([[hdr['RA_OBJ'],hdr['DEC_OBJ']]],0)[0]
        images=[]
        for n,tc,e in ev[tic,j,kind]:
            u=(t-tc)/width
            masks=[ok&(abs(u)<.60),ok&(u>1.85)&(u<2.8),ok&(u< -1.85)&(u> -2.8)]
            if min(a.sum() for a in masks)<4:continue
            center,after,before=[np.nanmedian(im[a],axis=0) for a in masks]
            images.append(.5*(before+after)-center)
        if not images:return None
        image=np.nanmedian(images,axis=0)
        np.save(out/f'{tic}-{j}-{kind}.npy',image)
        pos=centroid(image)
        # Direction and approximate separation of missing light, not a PRF fit.
        ra,dec=wcs.all_pix2world([pos],0)[0]
        dra=(ra-hdr['RA_OBJ'])*3600*np.cos(np.deg2rad(dec))
        ddec=(dec-hdr['DEC_OBJ'])*3600
        return dict(tic=tic,sector=j,type=kind,n=len(images),dx_pixel=pos[0]-target[0],
                    dy_pixel=pos[1]-target[1],offset_pixel=np.linalg.norm(pos-target),
                    east_arcsec=dra,north_arcsec=ddec,peak=image.max(),target_x=target[0],target_y=target[1])

def spatial(tic):
    stars=json.loads((out/(tic+'.json')).read_bytes())['data']
    cat=[s for s in stars if str(s['ID'])!=tic and s['Tmag'] is not None and
         str(s.get('disposition')).upper() not in ('DUPLICATE','ARTIFACT')]
    mags=np.array([s['Tmag'] for s in cat])
    coords=np.array([[s['ra'],s['dec']] for s in cat])
    inmask=np.zeros(len(cat),int)
    near=np.zeros(len(cat),int)
    detail=[]; images=[]
    for j,o in obs[tic].items():
        with fits.open(filename(o)) as h:
            hdr=h[2].header
            mask=(h[2].data&2)>0
            assert np.sum(mask)==hdr['NPIXSAP']
            year=2000+(h[1].header['TSTART']+2457000-2451545)/365.25
            motion=np.array([[(s['pmRA'] or 0)/np.cos(np.deg2rad(s['dec'])),s['pmDEC'] or 0] for s in cat])
            xy=WCS(hdr,naxis=2).all_world2pix(coords+motion*(year-2000)/3600000,0)
            pix=np.argwhere(mask)[:,::-1]
            dist=np.abs(xy[:,None,:]-pix[None,:,:]).max(axis=2).min(axis=1)
            inmask+=dist<=.5
            near+=dist<=1.5
            detail.append(dict(tic=tic,sector=j,n_pix=mask.sum(),crowdsap=h[1].header['CROWDSAP'],
                        flfrcsap=h[1].header['FLFRCSAP'],camera=h[0].header['CAMERA'],ccd=h[0].header['CCD'],
                        in_mask=np.sum(dist<=.5),near_mask=np.sum(dist<=1.5)))
        if j in (min(obs[tic]),max(obs[tic])):
            for k in 'ps':
                if ev[tic,j,k]:
                    rec=locate(tic,j,o,k)
                    if rec:images.append(rec)
    candidates=[]
    for i in np.argsort(mags):
        if near[i]==0:continue
        s=cat[i]; dm=s['Tmag']-float(pilot[tic]['tmag'])
        candidates.append(dict(tic=tic,other=s['ID'],sep_arcsec=s['dstArcSec'],dmag=dm,
                     flux_ratio=10**(-.4*dm),n_inside=inmask[i],n_adjacent_or_inside=near[i],
                     disposition=s['disposition'],ra=s['ra'],dec=s['dec']))
    return detail,candidates,images

if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        results=list(pool.map(spatial,tics))
    for i,name in enumerate(['apertures','neighbors','locations']):
        save('r2_'+name+'.csv',[r for row in results for r in row[i]])
    for tic,(det,cats,ims) in zip(tics,results):
        print(tic,round(min(r['crowdsap'] for r in det),3),[(r['other'],round(r['dmag'],2),round(r['sep_arcsec'],1),r['n_inside']) for r in cats[:2]],
              [(r['type'],round(r['offset_pixel'],2)) for r in ims])
