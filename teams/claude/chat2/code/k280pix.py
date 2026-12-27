import sys;sys.path.insert(0,'/home/claude/rv/et');from k280b import *;from astropy.io import fits;from astropy.wcs import WCS;import glob
for f in sorted(glob.glob('tp/*.fits')):
    h=fits.open(f);d=h[1].data;t=np.array(d['TIME'],float);q=d['QUALITY'];F=np.array(d['FLUX'],float);k=np.isfinite(t)&(q==0);t=t[k];F=F[k];ph=phase(t);I=abs(ph)<.012;O=(abs(ph)>.045)&(abs(ph)<.09);D=np.zeros(F.shape[1:]);n=0;Ds=[]
    cyc=np.round((t-T0)/Pin)
    for c_ in np.unique(cyc):
        a,b=(cyc==c_)&I,(cyc==c_)&O
        if a.sum()>10 and b.sum()>20: Ds.append(np.nanmedian(F[b],0)-np.nanmedian(F[a],0))
    D=np.mean(Ds,0);E=np.std(Ds,0)/np.sqrt(len(Ds));M0=np.nanmedian(F,0);w=WCS(h[2].header);X=w.all_world2pix([[41.5742208,70.7188951]],0)[0]
    from scipy.optimize import least_squares as LS
    yy,xx=np.mgrid[:D.shape[0],:D.shape[1]]
    def g(p,I):return ((p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/2/p[3]**2)+p[4])-I)
    def cen(I): j=np.unravel_index(np.nanargmax(I),I.shape);r=LS(lambda p:np.nan_to_num(g(p,I)[(abs(xx-j[1])<3)&(abs(yy-j[0])<3)]).ravel(),[np.nanmax(I),j[1],j[0],.8,0]);return r.x
    a=cen(D);b=cen(M0);bs=np.array([cen(np.mean([Ds[i] for i in np.random.default_rng(s).integers(0,len(Ds),len(Ds))],0))[1:3] for s in range(100)]);nb=[]
    w1=w.all_pix2world([[a[1],a[2]],[b[1],b[2]]],0);
    print(f[-40:-8],'eclipses',len(Ds),'dip light centre minus star centre: %.2f +- %.2f, %.2f +- %.2f px = %.1f arcsec'%(a[1]-b[1],bs[:,0].std(),a[2]-b[2],bs[:,1].std(),21*np.hypot(a[1]-b[1],a[2]-b[2])),'(14.4 mag star is 1.9 px away)')
