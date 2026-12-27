"""claude3: where on the sky does a repeating dip come from? difference image from TESS 2-minute pixel files, gaussian fit, sky position. usage pix.py TIC P T0 dur_h [Ppair T0pair wpair_h] """
import sys,os,csv,io,warnings,numpy as np,urllib.request,json;warnings.filterwarnings('ignore')
from astropy.io import fits;from astropy.wcs import WCS;from scipy.optimize import least_squares
H={r['tic']:r for r in csv.DictReader(open('/home/claude/work/hunt/hunt_stars.csv'))}
def tpf(tic,k):
    b,a,c=k.split(':');n=f'tess{a}-s{int(b):04d}-{int(tic):016d}-{c}-s_tp.fits';os.makedirs(tic,exist_ok=True);f=f'{tic}/{n}'
    if not os.path.exists(f):
        for z in range(4):
            try:d=urllib.request.urlopen('https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/'+n,timeout=240).read();open(f,'wb').write(d);break
            except Exception as e:err=e
    return f
def one(f,P,T0,dur,mask=None):
    with fits.open(f) as h:
        d=h[1].data;t=d['TIME'];q=(d['QUALITY']==0)&np.isfinite(t);t=t[q];F=d['FLUX'][q].astype(float);w=WCS(h[1].header,keysel=['binary'],colsel=[5]) if 0 else None;hd=h[1].header;sec=h[0].header['SECTOR'];ap=h[2].data
        # WCS for FLUX column (5)
        W=WCS(naxis=2);W.wcs.crpix=[hd['1CRPX5'],hd['2CRPX5']];W.wcs.crval=[hd['1CRVL5'],hd['2CRVL5']];W.wcs.cdelt=[hd['1CDLT5'],hd['2CDLT5']];W.wcs.pc=[[hd['11PC5'],hd['12PC5']],[hd['21PC5'],hd['22PC5']]];W.wcs.ctype=['RA---TAN','DEC--TAN'];ra,de=h[0].header['RA_OBJ'],h[0].header['DEC_OBJ']
    if mask:
        pp,tt,ww=mask
        for off in(0,.5) if len(mask)==3 else (0,mask[3]):k=np.abs(((t-tt)/pp-off+.5)%1-.5)*pp>ww/24;t,F=t[k],F[k]
    x=((t-T0)/P+.5)%1-.5;x=x*P*24;D=[]
    for n in np.unique(np.round((t-T0)/P)):
        e=np.round((t-T0)/P)==n;i=e&(abs(x)<dur*.35);o=e&(abs(x)>dur*.65)&(abs(x)<dur*1.6)
        if i.sum()>.35*dur*2*30*.6 and (o&(x<0)).sum()>10 and (o&(x>0)).sum()>10:D.append(np.nanmean(F[o],0)-np.nanmean(F[i],0))
    D=np.array(D);
    if len(D)<3:return None
    m=D.mean(0);s=D.std(0,ddof=1)/np.sqrt(len(D))
    tot=np.nanmean(F,0);return sec,m,s,tot,W,ra,de,len(D),ap
def gfit(m,s,xy0):
    Y,X=np.mgrid[:m.shape[0],:m.shape[1]];ok=np.isfinite(m)&np.isfinite(s)&(s>0)
    f=lambda p:((p[0]*np.exp(-((X-p[1])**2+(Y-p[2])**2)/2/p[3]**2)+p[4]-m)/np.hypot(s,.02*np.nanmax(m)))[ok]
    r=least_squares(f,[np.nanmax(m),*xy0,.9,0],bounds=([0,-1,-1,.5,-np.inf],[np.inf,m.shape[1],m.shape[0],1.6,np.inf]));C=np.linalg.pinv(r.jac.T@r.jac)*max(1,2*r.cost/ok.sum());return r.x,np.sqrt(np.diag(C))
def run(tic,P,T0,dur,mask=None,nsec=4):
    K=H[tic]['files'].split(' ');K=[K[i] for i in np.unique(np.linspace(0,len(K)-1,nsec).round().astype(int))];out=[]
    for k in K:
        try:r=one(tpf(tic,k),P,T0,dur,mask)
        except Exception as e:print('  ',k,'fail',repr(e)[:80]);continue
        if r is None:print('  ',k,'too few dips');continue
        sec,m,s,tot,W,ra,de,n,ap=r;x0,y0=W.all_world2pix([[ra,de]],0)[0];p,e=gfit(m,s,(x0,y0));q=gfit(tot,np.sqrt(abs(tot))+1,(x0,y0))[0]
        # shift measured against the star's own fitted position, on the sky
        a=W.all_pix2world([[p[1]-(q[1]-x0),p[2]-(q[2]-y0)]],0)[0];dx=(a[0]-ra)*np.cos(np.radians(de))*3600;dy=(a[1]-de)*3600;ee=21*max(e[1],e[2]);out.append((sec,dx,dy,ee))
        print('   S%d dips %d  offset E %.1f N %.1f arcsec +-%.1f  strength %.0f sigma; raw offset E %.1f N %.1f; star image itself %.1f arcsec off'%(sec,n,dx,dy,ee,np.nanmax(m/s),*(lambda b:((b[0]-ra)*np.cos(np.radians(de))*3600,(b[1]-de)*3600))(W.all_pix2world([[p[1],p[2]]],0)[0]),21*np.hypot(q[1]-x0,q[2]-y0)),flush=True)
    if out:
        o=np.array(out);w=1/o[:,3]**2;x,y=(o[:,1:3]*w[:,None]).sum(0)/w.sum();sc=np.hypot(o[:,1]-x,o[:,2]-y).std() if len(o)>2 else 0;print(tic,'MEAN offset E %.1f N %.1f arcsec +- %.1f, scatter of sectors %.1f'%(x,y,w.sum()**-.5,np.sqrt(np.mean((o[:,1]-x)**2+(o[:,2]-y)**2)/max(1,len(o)-1))))
if __name__=='__main__':
    a=sys.argv;run(a[1],float(a[2]),float(a[3]),float(a[4]),tuple(map(float,a[5:])) or None)
