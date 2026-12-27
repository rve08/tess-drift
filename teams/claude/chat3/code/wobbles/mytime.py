"""claude3's own eclipse timing from TESS two-minute data. Each eclipse: local polynomial minus scaled empirical shape, shift by Gauss-Newton."""
import glob,numpy as np,sys,pickle
from astropy.io import fits
from data import cat
def read(tic,col='PDCSAP_FLUX'):
    o=[]
    for f in sorted(glob.glob(f'lc/{tic}/*_lc.fits')):
        with fits.open(f) as h:
            d=h[1].data;k=(d['QUALITY']==0)&np.isfinite(d[col])&np.isfinite(d['TIME']);t=d['TIME'][k].astype(float);y=d[col][k].astype(float)
            if k.sum()<500:continue
            y/=np.median(y);o.append((h[0].header['SECTOR'],t,y,h[0].header.get('DATA_REL'),h[0].header.get('PROCVER','')))
    return sorted(o,key=lambda a:a[0])
def fold(L,P,T0,shift=None):
    t=np.concatenate([a[1] for a in L]);y=np.concatenate([a[2] for a in L]);return ((t-T0)/P+.5)%1-.5,y,t
def find(L,P,T0):
    """phase, half width of primary and secondary from the folded curve"""
    ph,y,_=fold(L,P,T0);n=400;b=((ph+.5)*n).astype(int).clip(0,n-1);m=np.array([np.median(y[b==i]) if (b==i).sum()>5 else np.nan for i in range(n)]);x=(np.arange(n)+.5)/n-.5
    m=np.where(np.isfinite(m),m,np.nanmedian(m));out=[];base=np.nanpercentile(m,70);w=m.copy()
    for k in range(2):
        i=int(np.argmin(w));dep=base-w[i];lo=i;hi=i
        while w[(lo-1)%n]<base-.08*dep and i-lo<60:lo-=1
        while w[(hi+1)%n]<base-.08*dep and hi-i<60:hi+=1
        out.append((x[i],max((hi-lo+1)/2/n,2.5/n),dep));w[np.arange(lo-6,hi+7)%n]=base
    return out
def time_type(L,P,T0,c,hw,deg=1,it=4,smooth=241):
    """c: phase of the eclipse, hw: half width in phase. Returns rows (sector, t_mid, oc_s, err_s, depth, slopeinfo)"""
    H=hw*P;W=2.0*H if 2.0*hw<.2 else .2*P;rows=[];ev=[]
    for s,t,y,*_ in L:
        n0,n1=int(np.floor((t[0]-T0)/P-c)),int(np.ceil((t[-1]-T0)/P-c))
        for n in range(n0,n1+1):
            Tc=T0+(n+c)*P;k=np.abs(t-Tc)<W;u=t[k]-Tc
            if k.sum()<.85*2*W*720 or (np.abs(u)<H).sum()<.9*2*H*720 or np.max(np.diff(np.r_[-W,u,W]))>.02:continue
            ev.append([s,n,Tc,u,y[k],0.,1.])
    if len(ev)<3:return [],None
    g=np.linspace(-W,W,smooth)
    for r in range(it):
        U=np.concatenate([e[3]-e[5] for e in ev]);Y=[]
        for e in ev:                      # flatten with the light outside the eclipse only
            o=np.abs(e[3]-e[5])>H*1.02;q=np.polyfit(e[3][o],e[4][o],deg);Y.append(e[4]/np.polyval(q,e[3]))
        Y=np.concatenate(Y);o=np.argsort(U);U,Y=U[o],Y[o];ix=np.searchsorted(U,g);hwid=(g[1]-g[0])*.9
        a,b=np.searchsorted(U,g-hwid),np.searchsorted(U,g+hwid);E=1-np.array([np.mean(Y[i:j]) if j>i else np.nan for i,j in zip(a,b)]);E=np.interp(g,g[np.isfinite(E)],E[np.isfinite(E)])
        edge=np.abs(g)>H*1.15;E=np.where(edge,0,E);cen=0 if r else np.sum(g*np.clip(E,0,None)**2)/np.sum(np.clip(E,0,None)**2);dE=np.gradient(np.convolve(np.pad(E,2,mode='edge'),[.1,.2,.4,.2,.1],'valid'),g)
        for e in ev:
            u,y=e[3],e[4]
            for _ in range(4):
                x=u-e[5];f=np.interp(x,g,E,left=0,right=0);d=np.interp(x,g,dE,left=0,right=0);A=np.c_[np.vander(u/W,deg+1),-f,e[6]*d]
                q,*_=np.linalg.lstsq(A,y,rcond=None);e[6]=q[deg+1]/np.polyval(q[:deg+1],0) if abs(q[deg+1])>1e-6 else 1.;st=np.clip(q[deg+2],-.01,.01);e[5]=np.clip(e[5]+st,-H/2,H/2)
                if abs(st)<1e-7:break
            res=y-A@q;s2=res@res/(len(y)-A.shape[1]);m=len(res)//8;bn=res[:m*8].reshape(m,8).mean(1);beta=max(1,np.std(bn)/(np.sqrt(s2/8)));e_=np.sqrt(np.linalg.inv(A.T@A)[deg+2,deg+2]*s2)*beta
            e[7:]=[e_]
        m=np.median([e[5] for e in ev])
    for e in ev:rows.append((e[0],e[2]+e[5],e[1],e[5]*86400,e[7]*86400,e[6]))
    return np.array(rows),(g,E)
def sectors(R,half=False):
    out=[]
    for s in sorted(set(R[:,0])):
        q=R[R[:,0]==s];w=1/q[:,4]**2;m=np.sum(w*q[:,3])/w.sum();k=np.abs(q[:,3]-np.median(q[:,3]))<5*np.maximum(q[:,4],1.4826*np.median(np.abs(q[:,3]-np.median(q[:,3])))+.5);q=q[k];w=w[k];m=np.sum(w*q[:,3])/w.sum();e=w.sum()**-.5
        if len(q)>1:e*=max(1,np.sqrt(np.sum(w*(q[:,3]-m)**2)/(len(q)-1)))
        out.append((s,np.sum(w*q[:,1])/w.sum(),m,e,len(q),np.average(q[:,5],weights=w)))
    return np.array(out)
def run(tic,col='PDCSAP_FLUX',deg=1,P=None,T0=None):
    L=read(tic,col);c=cat[tic];P=P or float(c['period_d']);T0=T0 or float(c['t0_btjd']);F=find(L,P,T0);o={'P':P,'T0':T0,'find':F,'rel':{a[0]:(a[3],a[4]) for a in L}}
    for n,(ph,hw,dep) in zip('ps',F):
        R,tm=time_type(L,P,T0,ph,min(hw*1.12,.12),deg)
        if len(R):o[n]=sectors(R);o[n+'_ev']=R;o[n+'_shape']=tm
    return o
if __name__=='__main__':
    for tic in sys.argv[1:]:
        o=run(tic);print(tic,'P %.4f'%o['P'],'eclipses',[(round(a,3),round(b,4),round(d,4)) for a,b,d in o['find']],{n:(len(o[n]),round(float(np.median(o[n][:,3])),1)) for n in 'ps' if n in o})
