# Where on the sky do two rhythms come from? Every pixel is fitted with the folded shape of each rhythm; the amplitude maps give two places.
import sys,os,io,json;sys.path.insert(0,'code')
import numpy as np,requests,time
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
import tce_lc as L, gq
def tpf(t,s):
    f=f'tpf/{t}_{s}.npz'
    if os.path.exists(f):return f
    st,sc=L.NM[s]
    for k in range(4):
        try:
            r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':f'mast:TESS/product/tess{st}-s{s:04d}-{t:016d}-{sc}-s_tp.fits'},timeout=300)
            if r.status_code!=200:return None
            h=fits.open(io.BytesIO(r.content));d=h[1].data;q=(d['QUALITY']==0)&np.isfinite(d['TIME']);T=d['TIME'][q];F=d['FLUX'][q].astype('f4')
            n=len(T)//5;T=T[:n*5].reshape(n,5).mean(1);F=np.nanmean(F[:n*5].reshape(n,5,*F.shape[1:]),1);w=WCS(h[2].header);np.savez(f,T=T,F=F,ap=h[2].data,hdr=h[2].header.tostring());return f
        except Exception as e:time.sleep(4)
    return None
def shape(t,y,p,t0,n=80):
    i=np.minimum(((((t-t0)/p)%1)*n).astype(int),n-1);m=np.array([np.median(y[i==k]) if (i==k).sum()>1 else np.nan for k in range(n)]);g=np.isfinite(m);c=(np.arange(n)+.5)/n;m=np.interp(c,np.r_[c[g]-1,c[g],c[g]+1],np.r_[m[g],m[g],m[g]]);return lambda x:np.interp(((x-t0)/p)%1,np.r_[c[-1]-1,c,c[0]+1],np.r_[m[-1],m,m[0]])
def centre(M,E):
    """Gaussian of free width on the amplitude map"""
    ny,nx=M.shape;Y,X=np.mgrid[:ny,:nx];g=np.isfinite(M)&np.isfinite(E)&(E>0);j=np.nanargmax(np.where(g,M,-np.inf));y0,x0=np.unravel_index(j,M.shape);r=lambda q:((M-q[4]-q[0]*np.exp(-((X-q[1])**2+(Y-q[2])**2)/2/q[3]**2))/E)[g];b=least_squares(r,[M[y0,x0],x0,y0,.9,0],loss='soft_l1',bounds=([0,-1,-1,.5,-np.inf],[np.inf,nx,ny,2.2,np.inf]),x_scale=[max(M[y0,x0],1e-9),.3,.3,.2,max(M[y0,x0],1e-9)]);C=np.linalg.pinv(b.jac.T@b.jac)*max(1,2*b.cost/max(g.sum()-5,1));return b.x,np.sqrt(np.diag(C))
def run(t,Pa,Ta,Pb,Tb,secs,ra,dec):
    out=[]
    for s in secs:
        f=tpf(t,s)
        if not f:print(t,s,'no pixels');continue
        d=np.load(f);T,F=d['T'],d['F'];w=WCS(fits.Header.fromstring(str(d['hdr'])));ap=(d['ap']&2)>0;y=np.nansum(F[:,ap],1);g=np.isfinite(y)&(y>0);T,F,y=T[g],F[g],y[g];m0=np.median(y);z=y/m0-1
        e=np.r_[0,np.flatnonzero(np.diff(T)>.4)+1,len(T)];tr=[]
        for a,b in zip(e[:-1],e[1:]):
            if b-a<100:continue
            u=np.zeros((len(T),5));xx=np.linspace(-1,1,b-a);u[a:b]=np.stack([xx**k for k in range(5)],1);tr.append(u)
        tr=np.concatenate(tr,1);k=np.abs(tr).sum(1)>0;T,F,z,tr=T[k],F[k],z[k],tr[k];r=z.copy();A=B=0
        sa=sb=lambda x:np.zeros_like(x)
        for it in range(6):
            q=np.linalg.lstsq(tr,z-A-B,rcond=None)[0];b0=tr@q;sa=shape(T,z-b0-B,Pa,Ta);A=sa(T);sb=shape(T,z-b0-A,Pb,Tb);B=sb(T)
        X=np.c_[A,B,tr];H=np.linalg.pinv(X);P=F.reshape(len(T),-1)/m0;ok=np.isfinite(P).all(0);co=np.full((2,P.shape[1]),np.nan);er=co.copy();c=H@P[:,ok];res=P[:,ok]-X@c;G=np.linalg.inv(X.T@X+1e-12*np.eye(X.shape[1]));sd=res.std(0);co[:,ok]=c[:2];er[:,ok]=np.sqrt(np.diag(G)[:2])[:,None]*sd*3;R=[]
        for j in(0,1):
            q,qe=centre(co[j].reshape(F.shape[1:]),np.maximum(er[j].reshape(F.shape[1:]),.01*np.nanmax(np.abs(co[j]))));a,dd=w.all_pix2world(q[1],q[2],0);R.append(((float(a)-ra)*np.cos(np.radians(dec))*3600,(float(dd)-dec)*3600,qe[1]*21,qe[2]*21))
        out.append((s,*R));print(f'  s{s}: known pair at E {R[0][0]:+.1f} N {R[0][1]:+.1f} (+-{R[0][2]:.1f}) | second at E {R[1][0]:+.1f} N {R[1][1]:+.1f} (+-{R[1][2]:.1f}) | apart E {R[1][0]-R[0][0]:+.1f} N {R[1][1]-R[0][1]:+.1f} arcsec; p-p {100*np.ptp(sa(T)):.2f}% {100*np.ptp(sb(T)):.3f}%',flush=True)
    if out:
        D=np.array([[o[2][0],o[2][1],o[2][0]-o[1][0],o[2][1]-o[1][1]] for o in out]);print('  median second source: E %+.1f N %+.1f; minus pair: E %+.1f N %+.1f; scatter %.1f %.1f'%(*np.median(D,0),*(D[:,2:].std(0))))
    r=gq.q(f"SELECT source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},0.02)) AND phot_g_mean_mag<18")
    if not isinstance(r,str):
        r['E']=(r.ra-ra)*np.cos(np.radians(dec))*3600;r['N']=(r.dec-dec)*3600;print('  stars:',' '.join(f'[G{a.phot_g_mean_mag:.1f} E{a.E:+.1f} N{a.N:+.1f} {int(a.source_id)}]' for a in r.sort_values('phot_g_mean_mag').head(9).itertuples()))
if __name__=='__main__':
    for t,Pb,Tb in json.loads(sys.argv[1]):
        P,T,Y,W,S,_=L.left(t);st=L.ST[t];sec=L.sectors(t);n=int(sys.argv[2]) if len(sys.argv)>2 else 4;sec=[sec[i] for i in np.unique(np.linspace(0,len(sec)-1,min(n,len(sec))).round().astype(int))];print('TIC',t,'pair %.5f extra %.5f'%(P,Pb),'sectors',sec,flush=True)
        try:run(t,P,st[5],Pb,Tb,sec,st[1],st[2])
        except Exception as e:print('  error',repr(e)[:200])
