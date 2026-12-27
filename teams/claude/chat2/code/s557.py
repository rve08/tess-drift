import numpy as np,glob,sys
from astropy.io import fits
def load():
    out=[]
    for f in sorted(glob.glob('/home/claude/rv/et/lc/55746262/s*_SPOC.fits')):
        if 'TESS-SPOC' in f: continue
        h=fits.open(f);d=h[1].data;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);x1=np.array(d['MOM_CENTR1'],float)-np.array(d['POS_CORR1'],float);x2=np.array(d['MOM_CENTR2'],float)-np.array(d['POS_CORR2'],float);k=np.isfinite(t+y+x1+x2)&(d['QUALITY']==0);out.append(dict(s=int(f.split('/s')[-1][:4]),t=t[k],y=y[k]/np.median(y[k]),x=x1[k],z=x2[k],h=h[1].header,ap=h[2].header,mask=h[2].data,crowd=h[1].header['CROWDSAP']))
    return out
def smooth(t,y,win=.6,mask=None):
    # running median of 10-min bins over +-win days, eclipses masked if given; robust local parabola
    b=np.floor(t/(10/1440)).astype(int);u,i=np.unique(b,return_inverse=True);n=np.bincount(i);tb=np.bincount(i,t)/n;yb=np.bincount(i,y)/n
    ok=np.ones(len(tb),bool) if mask is None else ~mask(tb);o=np.full(len(tb),np.nan)
    for a in range(len(tb)):
        k=np.where((abs(tb-tb[a])<win)&ok)[0]
        if len(k)<30: continue
        x=tb[k]-tb[a];w=np.ones(len(k))
        for _ in range(3): c=np.polyfit(x,yb[k],2,w=w);r=yb[k]-np.polyval(c,x);s=1.48*np.median(abs(r))+1e-9;w=(abs(r)<3*s)*1.
        o[a]=c[2]
    return np.interp(t,tb[np.isfinite(o)],o[np.isfinite(o)]),tb,yb,o
if __name__=='__main__':
    L=load();print(len(L),'sectors',[l['s'] for l in L],'crowdsap',np.median([l['crowd'] for l in L]));T=[];Y=[]
    for l in L: m,tb,yb,o=smooth(l['t'],l['y']);k=np.isfinite(o);T.append(tb[k]);Y.append(yb[k]/o[k]-1)
    t=np.concatenate(T);y=np.concatenate(Y);s=1.48*np.median(abs(y));k=(y<6*s)&(y>-.02);t,y=t[k],y[k];np.savez('s557.npz',t=t,y=y);print('points',len(t),'scatter ppm',s*1e6)
