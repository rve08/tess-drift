from contact_get import *
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter
from scipy.optimize import least_squares
def mad(x):return np.median(abs(x-np.median(x)))*1.4826
P=.25804628;T=1819.18
ra,dec=86.38077005,58.98938927
def basis(t):
    x=2*np.pi*t[:,None]/P*np.arange(1,5)
    return np.c_[np.sin(x),np.cos(x)]
def solve(A,y):return np.linalg.lstsq(A,y,rcond=None)[0]
def extract(s):
    with fits.open(d/f's{s}.zip') as h:
        a=h[1].data;w=WCS(h[2].header)
        px,py=w.all_world2pix(ra,dec,0)
        t=a.TIME.astype(float);m=a.FLUX.astype(float)
        Y,X=np.indices(m.shape[1:]);R=np.hypot(X-px,Y-py)
        ok=(a.QUALITY==0)&np.isfinite(t)&np.isfinite(m).all(axis=(1,2))
        t=t[ok];m=m[ok]
    ref=np.median(m,axis=0)
    sky=(R>4)&(ref<np.percentile(ref,55))
    bg=np.median(m[:,sky],axis=1);m-=bg[:,None,None]
    c=np.median(np.diff(t))
    print('sector',s,'pix',float(px),float(py),'n',len(t),'span',t.min(),t.max(),'closest',(abs((t-T+77.36)%154.72-77.36)).min(),'cad',c)
    flux=np.array([m[:,R<r].sum(axis=1) for r in [1.01,1.51,2.1]]).T
    np.savetxt(f'contact_{s}.csv',np.c_[t,bg,flux],delimiter=',',header='btjd,sky,r1,r15,r21',comments='')
    B=basis(t);away=abs(t-T)>.8
    for f in flux.T:
        high=f-median_filter(f,size=int(.6/c)//2*2+1)
        keep=away&(abs(high)<6*mad(high[away]))
        z=solve(B[keep],high[keep]);wave=B@z
        print('out',np.round([np.median(f),np.ptp(wave),mad((high-wave)[keep]),np.hypot(z[1],z[5])],3))
        if s!=19:continue
        near=abs(t-T)<2.7
        out=near&away
        A=np.c_[np.ones(len(t)),t-T,B]
        z=solve(A[out],f[out]);wave=B@z[2:]
        smooth=median_filter(f,size=5)
        low=np.median(f[abs(t-T)<.125]);level=(low+z[0])/2
        k=np.where((abs(t-T)<.56)&(smooth<level))[0];l,r=t[k[0]]-c/2,t[k[-1]]+c/2
        mid=(r+l)/2;dur=r-l
        print('dip',np.round([mid,dur,z[0],low,1-low/z[0],np.ptp(wave),np.std((f-A@z)[out])],4))
        for ratio in [.5,.4,.6]:
            N=round(ratio*dur/c)
            idx=np.argsort(abs(t-mid))[:N];idx.sort()
            def amp(i):
                x=t[i]-np.mean(t[i]);a=np.c_[np.ones(len(i)),x,wave[i]]
                b=solve(a,f[i]);sig=np.linalg.norm(a@b-f[i])/np.sqrt(len(i)-3)
                return b[-1],np.linalg.pinv(a)[-1].dot(np.linalg.pinv(a)[-1])**.5*sig
            b,e=amp(idx)
            sim=np.array([amp(np.arange(j,j+N))[0] for j in range(len(t)-N) if away[j:j+N].all() and t[j+N-1]-t[j]<N*c*1.1])
            print('bottom',N,'factor,se,ref med,mad,sd,z,leq,n',np.round([b,e,np.median(sim),mad(sim),np.std(sim),(1-b)/max(e,np.std(sim)),sum(sim<=b),len(sim)],4))
    if s!=19:return
    flat=m.reshape(len(t),-1)
    bot=abs(t-T)<.14
    z=solve(A[out],flat[out]);drop=(z[0]-np.mean(flat[bot],axis=0)).reshape(X.shape)
    waveMap=solve(np.c_[A[out,:2],wave[out]],flat[out])[-1].reshape(X.shape)
    def loc(image):
        reg=R<2.8
        def res(v):
            x,y,a,b,h,F,o=v
            u=(X[reg]-x)/a;w=(Y[reg]-y)/b
            return F*np.exp(-.5*(u*u+w*w+2*h*u*w))+o-image[reg]
        v=least_squares(res,[px,py,.8,.8,0,np.max(image[reg]),0],bounds=([px-1.6,py-1.6,.38,.38,-.7,0,-np.inf],[px+1.6,py+1.6,1.6,1.6,.7,np.inf,np.inf])).x
        return v[:2]
    print('offsets pix drop, wave, distance',loc(drop)-[px,py],loc(waveMap)-[px,py],np.linalg.norm(loc(drop)-loc(waveMap)))
    print('gap',np.diff(t[near]).max(),'bg',np.median(bg[bot]),np.median(bg[out]),'outer peak vs central',abs(drop[R>4]).max(),drop.max())
    ref=z[0].reshape(X.shape);print('comparison',[(round(float(ref.flat[i]),1),round(float(drop.flat[i]/ref.flat[i]),4)) for i in np.argsort((ref*(R>4)).ravel())[-5:]])
    print('PRF flux ratio',[(r,drop[R<r].sum(),ref[R<r].sum()) for r in [1.5,2.5,3.5]])
    np.savez(d/'maps.npz',drop=drop,wave=waveMap,ref=ref)
if __name__=='__main__':
    for s in [19,59,73]:extract(s)
    for r in csv.DictReader(open(d/'near.csv')):
        dist=np.hypot((float(r['ra'])-ra)*np.cos(np.deg2rad(dec)),float(r['dec'])-dec)*3600
        if dist<24:print('neighbour',r['source_id'],dist,r['phot_g_mean_mag'],r['bp_rp'])
