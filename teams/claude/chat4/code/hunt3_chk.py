# leads: pair removed with a per-sector smooth fold, extra signal folded: odd/even, second dip, depth per sector
import numpy as np,glob,re,sys,warnings; warnings.filterwarnings('ignore'); from astropy.io import fits
def lc(tic):
    o=[]
    for f in sorted(glob.glob(f'lc/{tic}_*.fits'),key=lambda x:int(re.search(r'_(\d+)\.f',x)[1])):
        d=fits.open(f)[1].data; q=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME']); t=d['TIME'][q].astype(float); y=d['PDCSAP_FLUX'][q].astype(float); y/=np.median(y); n=5; m=len(t)//n*n; o.append((int(re.search(r'_(\d+)\.f',f)[1]),t[:m].reshape(-1,n).mean(1),np.median(y[:m].reshape(-1,n),1)))
    return o
def strip(L,P,Px,T,dur,nb=150):
    """remove the pair: sine series plus eclipse shape via median in phase bins over all sectors, using points outside the extra dips"""
    t=np.concatenate([a[1] for a in L]); s=np.concatenate([np.full(len(a[1]),a[0]) for a in L]); y=np.concatenate([a[2] for a in L]); z=((t-T)/Px+.5)%1-.5; out=np.abs(z*Px)>dur; ph=(t/P)%1; r=y.copy()
    for q in np.unique(s):
        m=s==q; b=(ph[m]*nb).astype(int); c=np.full(nb,np.nan); mo=out[m]
        for k in range(nb):
            v=y[m][(b==k)&mo]; c[k]=np.median(v) if len(v)>2 else np.nan
        g=np.isfinite(c); x=(np.arange(nb)+.5)/nb; r[m]=y[m]-np.interp(ph[m],np.r_[x[g]-1,x[g],x[g]+1],np.r_[c[g],c[g],c[g]])
    return t,s,r,ph
if __name__=='__main__':
    for tic,P,Px,T,dur in (('18915591',6.9856629,1.255842,.5233,.08),('117101700',2.7385302,1.532442,1.0706,.3),('421718004',4.4465994,4.650906,2.0230,.25)):
        L=lc(tic); t,s,r,ph=strip(L,P,Px,T,dur); 
        for pf,nm in ((Px,'P'),(2*Px,'2P')):
            h=((t-T)/pf)%1; n=60; print(tic,nm,'fold (ppm):',[int(1e6*np.median(r[(h*n).astype(int)==k])) for k in range(n)])
        for q in np.unique(s):
            m=s==q; z=(((t-T)/Px+.5)%1-.5)*Px; i=m&(np.abs(z)<dur*.35); o=m&(np.abs(z)>dur)&(np.abs(z)<3*dur); j=np.round((t-T)/Px).astype(int); print('   S%d'%q,'depth all %.0f +- %.0f ppm'%(1e6*(np.median(r[o])-np.median(r[i])),1e6*1.25*r[i].std()/np.sqrt(max(i.sum()/6,1))),'even %.0f odd %.0f'%tuple(1e6*(np.median(r[o])-np.median(r[i&(j%2==k)])) for k in (0,1)),'n',i.sum())
