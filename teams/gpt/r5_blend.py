"""Centroid test relative to measured baseline light. Check against aperture choice."""
from r5_time import *
from astropy.wcs import WCS
def one(tic,s,k):
    obj=np.load(root/f'diff_{tic}_{s}_{k}.npz')
    pt,nb=obj['target'],obj['neighbor']
    if tic==ids[1]:
        w=WCS(fits.getheader(paths[tic,s,'tp'],2),naxis=2)
        a=next(r for r in read(root/'parents.csv') if r['source_id']=='572053398603065731')
        nb=np.array(w.all_world2pix(float(a['ra']),float(a['dec']),0))
    y,x=np.indices(obj['mask'].shape)
    u=nb-pt;u/=np.linalg.norm(u)
    out=[]
    for rad in [1.5,2,2.5,3,3.5]:
        mask=np.hypot(x-pt[0],y-pt[1])<rad
        def center(image):return np.array([(image[mask]*z[mask]).sum()/image[mask].sum() for z in [x,y]])
        v=center(obj['image'])-center(obj['reference'])
        out.append(dict(tic=tic,sector=s,type=k,radius=rad,along=v@u,across=v@np.array([-u[1],u[0]])))
    return out
if __name__=='__main__':
    rows=[r for key in sorted(paths) if key[2]=='tp' for k in 'ps' for r in one(*key[:2],k)]
    save('r5_blend.csv',rows)
    for tic in ids:
        for rad in [1.5,2,2.5,3,3.5]:
            print(tic,rad,np.round([r['along'] for r in rows if r['tic']==tic and r['radius']==rad and r['type']=='p'],4))
