# Pixel by pixel: take out pair 1 (or any known periodic signals) with a folded median per pixel, then stack ALL eclipses of the signal of interest.
import numpy as np,glob,re,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.optimize import least_squares
from two import binmed,curve
def cube(f):
    h=fits.open(f); d=h[1].data; q=d['QUALITY']==0; t=d['TIME'][q].astype(float); F=d['FLUX'][q].astype(float); ok=np.isfinite(t); t,F=t[ok],F[ok]; return t,F,WCS(h[2].header)
def prf(D,tx,ty,xx,yy,R=3.):
    r=np.hypot(xx-tx,yy-ty)<R; s=np.nanmax(np.abs(D[r])); g=lambda p:(p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/2/p[3]**2)+p[4]-D/s)[r]; z=least_squares(g,[1,tx,ty,.8,0],bounds=([-5,tx-2.5,ty-2.5,.4,-3],[5,tx+2.5,ty+2.5,1.6,3])).x; return z[1],z[2],z[3]
def image(t,F,sig,remove,rows,cols):
    """difference image of signal sig=(P,T,hw,hc) after removing the folded curves of the signals in remove=(P,T,nbins)"""
    P,T,hw,hc=sig; x=(((t-T)/P+.5)%1-.5)*P; near=np.abs(x)<hw; n=np.round((t-T)/P).astype(int); D=np.full(F.shape[1:],np.nan); I=[]
    U=[k for k in np.unique(n) if ((n==k)&(np.abs(x)<hc)).sum()>5 and ((n==k)&(np.abs(x)>hw)&(np.abs(x)<2.2*hw)).sum()>12]
    G=np.full((len(U),)+F.shape[1:],np.nan)
    for i in rows:
        for j in cols:
            y=F[:,i,j]; 
            if not np.isfinite(y).all(): continue
            y=y-np.median(y)
            for P0,T0,nb in remove: p=((t-T0)/P0)%1; y=y-curve(p,binmed(p[~near],y[~near],nb))
            for a,k in enumerate(U):
                m=n==k; o=m&(np.abs(x)>hw)&(np.abs(x)<2.2*hw); c=np.polyfit(x[o],y[o],1); q=m&(np.abs(x)<hc); G[a,i,j]=np.mean(np.polyval(c,x[q])-y[q])
    return G
def locate(tic,signals,ra,dec,pmra,pmdec,name_ref=None):
    res={}
    for f in sorted(glob.glob(f'tp/{tic}_*.fits'),key=lambda x:int(re.search(r'_(\d+)\.fits',x)[1])):
        s=int(re.search(r'_(\d+)\.fits',f)[1]); t,F,w=cube(f); ok=np.isfinite(F).reshape(len(F),-1).sum(1)>0; t,F=t[ok],F[ok]; yr=(np.median(t)+2457000-2457389)/365.25; r0,d0=ra+pmra/3.6e6*yr/np.cos(np.radians(dec)),dec+pmdec/3.6e6*yr; tx,ty=map(float,w.all_world2pix(r0,d0,0)); yy,xx=np.indices(F.shape[1:]); rows=range(max(0,int(round(ty))-3),min(F.shape[1],int(round(ty))+4)); cols=range(max(0,int(round(tx))-3),min(F.shape[2],int(round(tx))+4))
        for nm,(sig,rem) in signals.items():
            G=image(t,F,sig,rem,rows,cols)
            if len(G)<3: continue
            fn=lambda A:prf(np.nan_to_num(A),tx,ty,xx,yy)
            p=fn(np.nanmean(G,0)); rng=np.random.default_rng(2); B=np.array([fn(np.nanmean(G[rng.integers(0,len(G),len(G))],0)) for _ in range(60)]); e=1.48*np.median(np.abs(B[:,:2]-np.median(B[:,:2],0)),0); c=w.all_pix2world([[p[0],p[1]]],0)[0]; res.setdefault(nm,{})[s]=((c[0]-r0)*np.cos(np.radians(dec))*3600,(c[1]-d0)*3600,*(21*e)); print(tic,'S%d %-16s n=%2d E %+6.2f N %+6.2f arcsec +- %.2f %.2f, width %.2f px, light %.0f'%(s,nm,len(G),*res[nm][s],p[2],np.nansum(np.nanmean(G,0))),flush=True)
    return res
def diff(r,a,b):
    S=[s for s in r[a] if s in r[b]]; d=np.array([[r[b][s][0]-r[a][s][0],r[b][s][1]-r[a][s][1]] for s in S]); e=np.array([np.hypot(np.mean(r[a][s][2:]),np.mean(r[b][s][2:])) for s in S]); w=1/(e**2+.3**2); m=(d*w[:,None]).sum(0)/w.sum(); print('  %s minus %s: E %+.2f N %+.2f, formal +- %.2f, sector scatter %.2f %.2f arcsec, %d sectors'%(b,a,*m,w.sum()**-.5,*(d.std(0,ddof=1)/np.sqrt(len(S))),len(S))); return m
if __name__=='__main__':
    P1,T1=np.load('p1_350622185.npy'); P2,T2=np.load('p2_350622185.npy'); r=locate('350622185',{'pair 1 main':((P1,T1,.09,.02),[(P2,T2,150)]),'pair 2':((P2,T2,.045,.02),[(P1,T1,250)])},87.54095816660,-56.80620512113,16.5,27.7); diff(r,'pair 1 main','pair 2')
