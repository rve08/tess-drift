# Where on the sky do the extra dips come from? Difference images from TESS target pixel files, main eclipses versus extra dips.
import sys,os,json,re,warnings,numpy as np,requests,time;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import shared as sh,pipeline as p
from astropy.io import fits
from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
from scipy.optimize import least_squares
from scipy.special import erf
def urls(tic):
    f=f'tp/{tic}_urls.json'
    if not os.path.exists(f):
        U=p.query([tic])[int(tic)];json.dump(sorted(u.replace('s_lc.fits','s_tp.fits') for u in U),open(f,'w'))
    return json.load(open(f))
def get(u):
    f='tp/'+u.split('/')[-1]
    for k in range(4):
        if os.path.exists(f) and os.path.getsize(f)>1e6:return f
        try:
            r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=240)
            if r.ok and r.content[:6]==b'SIMPLE':open(f,'wb').write(r.content);return f
        except Exception:pass
        time.sleep(4)
    return None
def psf(q,X,Y):
    A,x,y,s,b=q;g=lambda z,c:.5*(erf((z+.5-c)/(s*2**.5))-erf((z-.5-c)/(s*2**.5)));return A*g(X,x)*g(Y,y)+b
def fitc(D,E,x0,y0):
    ny,nx=D.shape;Y,X=np.mgrid[:ny,:nx];m=(np.hypot(X-x0,Y-y0)<3.6)&np.isfinite(D);f=lambda q:((psf(q,X,Y)-D)/E)[m]
    r=least_squares(f,[max(np.nansum(D[m]),1e-9),x0,y0,.75,0],bounds=([0,x0-4,y0-4,.45,-np.inf],[np.inf,x0+4,y0+4,1.6,np.inf]),x_scale=[max(np.nansum(D[m]),1e-9),.1,.1,.1,max(np.nanstd(D),1e-9)]);return r.x
def sector(f,tic,P2,t2,dur2,skip=.0):
    h=fits.open(f);d=h[1].data;q=(d['QUALITY']==0)&np.isfinite(d['TIME']);t=d['TIME'][q].astype(float);F=d['FLUX'][q].astype(float);s=h[0].header['SECTOR'];w=WCS(h[2].header);ra,dec=h[0].header['RA_OBJ'],h[0].header['DEC_OBJ'];x0,y0=[float(v) for v in w.all_world2pix(ra,dec,0)]
    r,ck=sh.clock(tic);P=ck['p'][1];T0=ck['p'][0]+ck['p'][2].get(s,0)/86400;hw=r['hw']/24;off=(ck['s'][0]-ck['p'][0]) if 's' in ck else None
    ph1=((t-T0+P/2)%P)-P/2;ph2=((t-t2+P2/2)%P2)-P2/2
    # pixel by pixel: divide out the pair with a folded median taken outside the extra dips
    nb=int(np.clip(P/(8/1440),60,400));bi=np.clip((((t-T0)/P)%1*nb).astype(int),0,nb-1);out2=np.abs(ph2)>dur2*.8;n,ny,nx=F.shape;med=np.nanmedian(F,0);M=np.full((nb,ny,nx),np.nan)
    for k in range(nb):
        m=(bi==k)&out2
        if m.sum()>=5:M[k]=np.nanmedian(F[m],0)
    ok=np.isfinite(M).all((1,2)) if np.isfinite(M).any() else np.zeros(nb,bool);R=F-M[bi];g=ok[bi]
    def diff(center,half,Z,use):
        o=[]
        for c in center:
            i=use&(np.abs(t-c)<half*.7);l=use&(np.abs(t-c)>half*1.3)&(np.abs(t-c)<half*1.3+.12)
            if i.sum()>=10 and (l&(t<c)).sum()>=10 and (l&(t>c)).sum()>=10:o.append(.5*(np.nanmean(Z[l&(t<c)],0)+np.nanmean(Z[l&(t>c)],0))-np.nanmean(Z[i],0))
        return np.array(o)
    c2=t2+np.arange(np.ceil((t[0]-t2)/P2),np.floor((t[-1]-t2)/P2)+1)*P2;c1=T0+np.arange(np.ceil((t[0]-T0)/P),np.floor((t[-1]-T0)/P)+1)*P
    D2=diff(c2,dur2/2,R,g);D1=diff(c1,hw*.6,F,np.ones(len(t),bool));return dict(s=s,x0=x0,y0=y0,wcs=w,D1=D1,D2=D2,med=med)
def run(tic,P2,t2,dur2,nmax=6,near=()):
    U=urls(tic)[:nmax] if nmax else urls(tic)
    with ThreadPoolExecutor(4) as ex:L=[f for f in ex.map(get,U) if f]
    A=[];print(tic,'pixel files',len(L))
    for f in L:
        z=sector(f,tic,P2,t2,dur2)
        if len(z['D2'])<2 or len(z['D1'])<2:print('  sector',z['s'],'too few usable dips');continue
        rng=np.random.default_rng(0);I1,I2=z['D1'].mean(0),z['D2'].mean(0);e1=np.maximum(z['D1'].std(0)/np.sqrt(len(z['D1'])),np.nanmedian(z['D1'].std(0))/np.sqrt(len(z['D1'])));e2=np.maximum(z['D2'].std(0)/np.sqrt(len(z['D2'])),np.nanmedian(z['D2'].std(0))/np.sqrt(len(z['D2'])))
        q1,q2=fitc(I1,e1,z['x0'],z['y0']),fitc(I2,e2,z['x0'],z['y0']);B=[]
        for _ in range(25):
            i=rng.integers(0,len(z['D2']),len(z['D2']));B.append(fitc(z['D2'][i].mean(0),e2,q2[1],q2[2])[1:3])
        sb=np.std(B,0);sk=[z['wcs'].all_pix2world(q[1],q[2],0) for q in(q1,q2)];off=[(float(sk[1][0]-sk[0][0])*np.cos(np.radians(float(sk[0][1])))*3600),float(sk[1][1]-sk[0][1])*3600];er=float(np.hypot(*sb)/2**.5*21)
        A.append((z['s'],*off,max(er,1.),q1[0],q2[0]));print('  sector %d: main eclipses %d, extra dips %d | extra dips are %.1f" E, %.1f" N of the main eclipses (+-%.1f") | light lost %.0f vs %.0f e/s'%(z['s'],len(z['D1']),len(z['D2']),*off,max(er,1.),q1[0],q2[0]))
        np.savez(f'tp/{tic}_s{z["s"]}_diff.npz',I1=I1,I2=I2,med=z['med'],x0=z['x0'],y0=z['y0'],q1=q1,q2=q2,e2=e2)
    if A:
        A=np.array(A);w=1/A[:,3]**2;m=(A[:,1:3]*w[:,None]).sum(0)/w.sum();s=np.hypot(1/np.sqrt(w.sum()),np.std(A[:,1:3],0,ddof=1)/np.sqrt(len(A)) if len(A)>1 else 0);print('  MEAN offset %.1f" E, %.1f" N, errors %.1f, %.1f'%(*m,*s))
        for nm,e,n in near:print('   neighbour %s at %.1f" E %.1f" N: %.1f" from the dip position; the star itself: %.1f"'%(nm,e,n,np.hypot(m[0]-e,m[1]-n),np.hypot(*m)))
        return m,s,A
if __name__=='__main__':
    a=sys.argv;run(a[1],float(a[2]),float(a[3]),float(a[4]),int(a[5]) if len(a)>5 else 6)
