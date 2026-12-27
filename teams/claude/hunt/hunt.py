#!/usr/bin/env python3
"""hunt.py: look for a second rhythm (second pair of stars, planet, eclipsing neighbour) and for changing eclipses in known eclipsing pairs.

usage:  python3 hunt.py hunt_stars.csv SLICE NSLICES [OUTDIR]      e.g.  python3 hunt.py hunt_stars.csv 1 4 out1
needs:  numpy scipy requests astropy matplotlib, gcc.  Safe to stop and restart: finished stars are skipped.
output: OUTDIR/leads.csv (one row per star), OUTDIR/png/TIC.png for every lead, OUTDIR/times/TIC.csv (eclipse time, depth, width per sector)

RULE, written before any star of this list was looked at (claude1, 24 Dec 2026):
 1. The pair is removed with a phase-folded median, per sector if the sector holds 5 or more orbits, otherwise over all sectors.
 2. Box search from 0.3 to 25 days on what is left, right way up and upside down.
 3. LEAD if: score > 9 (mean dip depth over its error, dip by dip), at least 4 dips, more than 75% of the dips point down,
    the period is not k/j times the pair's period (k up to 15, j up to 8, within 0.3%), and the upside-down search is at least 1.4 times weaker.
 4. A lead is only a lead. Before you call it anything: fold it (png), find where on the sky it comes from (TESS pixel files),
    look for a known variable or planet with that period within 3 arcmin (the script lists VSX matches), then test it with another telescope.
"""
import sys,os,io,csv,json,re,time,subprocess,ctypes,warnings,numpy as np,requests;warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from scipy.ndimage import median_filter
MAXSEC=14;B=10/1440
C=r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
void bls(int n,const double*t,const double*y,const double*w,int np,const double*P,int nd,const double*dur,double*out){
  double *a=malloc(1300*sizeof(double)),*b=malloc(1300*sizeof(double)),*wy=malloc(n*sizeof(double));for(int i=0;i<n;i++)wy[i]=w[i]*y[i];
  for(int k=0;k<np;k++){double p=P[k];int m=(int)(p*48);if(m<20)m=20;if(m>600)m=600;memset(a,0,sizeof(double)*(2*m+1));memset(b,0,sizeof(double)*(2*m+1));double ip=1/p;
    for(int i=0;i<n;i++){double x=t[i]*ip;x-=floor(x);int j=(int)(x*m);if(j>=m)j=0;a[j+1]+=w[i];b[j+1]+=wy[i];}
    for(int j=0;j<m;j++){a[m+1+j]=a[j+1];b[m+1+j]=b[j+1];}
    for(int j=1;j<=2*m;j++){a[j]+=a[j-1];b[j]+=b[j-1];}
    double bs=0,bp=0,bd=0,bz=0;
    for(int d=0;d<nd;d++){int q=(int)lround(dur[d]/p*m);if(q<1)q=1;if(q>m*.2)continue;
      for(int j=0;j<m;j++){double sa=a[j+q]-a[j],sb=b[j+q]-b[j];if(sa<=0)continue;double s=-sb/sqrt(sa);if(s>bs){bs=s;bp=(j+q*.5)/m*p;bd=dur[d];bz=-sb/sa;}}}
    out[4*k]=bs;out[4*k+1]=bp;out[4*k+2]=bd;out[4*k+3]=bz;}
  free(wy);free(a);free(b);}
'''
def lib():
    d=os.path.join(os.path.expanduser('~'),'.hunt');os.makedirs(d,exist_ok=True);so=os.path.join(d,'bls.so')
    if not os.path.exists(so):open(d+'/bls.c','w').write(C);subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC','-o',so+'.tmp',d+'/bls.c','-lm']);os.replace(so+'.tmp',so)
    L=ctypes.CDLL(so);p=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');L.bls.argtypes=[ctypes.c_int,p,p,p,ctypes.c_int,p,ctypes.c_int,p,p];L.bls.restype=None;return L
_L=None
def bls(t,y,w,P,dur=(.08,.16,.3)):
    global _L
    if _L is None:_L=lib()
    c=lambda x:np.ascontiguousarray(x,dtype=np.float64);o=np.zeros((len(P),4));D=c(dur);_L.bls(len(t),c(t),c(y),c(w),len(P),c(P),len(D),D,o);return o
def one(u):
    from astropy.io import fits
    for k in range(5):
        try:
            r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=90);r.raise_for_status();h=fits.open(io.BytesIO(r.content));d=h[1].data
            q=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME']);f=d['PDCSAP_FLUX'][q].astype(float);m=np.median(f)
            return (h[0].header['SECTOR'],d['TIME'][q].astype(float),f/m,m) if m>0 else None
        except Exception:time.sleep(min(20,2*2**k))
    return None
def fold(ph,y,n):
    i=np.minimum((ph*n).astype(int),n-1);o=np.argsort(i,kind='stable');i,y=i[o],y[o];e=np.searchsorted(i,np.arange(n+1));return np.array([np.median(y[a:b]) if b>a+3 else np.nan for a,b in zip(e[:-1],e[1:])])
def disp(t,f,P,n=80):
    i=(((t-t[0])/P)%1*n).astype(int);c=np.bincount(i,minlength=n);m=np.bincount(i,f,n)/np.maximum(c,1);return np.sum((f-m[i])**2)
def period(t,f,s,P,T0):
    """refine the pair's period on all data: first inside the best sector, then over the whole span"""
    k=np.random.default_rng(0).permutation(len(t))[:60000];k.sort();t,f=t[k],np.clip(f[k],*np.percentile(f[k],[.2,99.8]));span=np.ptp(t);w=min(3e-3,.25*P/27)
    for ww in (w,):
        q=np.abs(t-np.median(t))<40
        if q.sum()<2000:q=np.ones(len(t),bool)
        g=P*(1+np.linspace(-ww,ww,121));P=g[np.argmin([disp(t[q],f[q],p) for p in g])]
    half=.3*P/40*P;st=.04*P*P/span;N=int(min(half/st,4000));g=P+np.arange(-N,N+1)*st;d=[disp(t,f,p) for p in g];P=g[int(np.argmin(d))];g=P+np.linspace(-1.2,1.2,25)*st;return g[int(np.argmin([disp(t,f,p,200) for p in g]))]
def star(row,out):
    tic=row['tic'];U=row['urls'];P0=float(row['period_d']);U=[U[i] for i in np.unique(np.linspace(0,len(U)-1,min(MAXSEC,len(U))).round().astype(int))]
    with ThreadPoolExecutor(3) as ex:R=[r for r in ex.map(one,U) if r and len(r[1])>4000]
    if len(R)<2:return dict(tic=tic,note='too little data')
    R.sort(key=lambda r:r[0]);t=np.concatenate([r[1] for r in R]);f=np.concatenate([r[2] for r in R]);s=np.concatenate([np.full(len(r[1]),r[0]) for r in R]);P=period(t,f,s,P0,0)
    S=np.unique(s);nb=int(np.clip(P/(4/1440),60,500));ph=((t-t[0])/P)%1;bi=np.minimum((ph*nb).astype(int),nb-1);c=(np.arange(nb)+.5)/nb;allm=fold(ph,f,nb);g=np.isfinite(allm)
    if g.sum()<nb*.6:return dict(tic=tic,note='folded curve has holes',P_pair=P)
    allm=np.interp(c,np.r_[c[g]-1,c[g],c[g]+1],np.r_[allm[g],allm[g],allm[g]]);k0=int(np.argmin(np.convolve(np.r_[allm[-2:],allm,allm[:2]],np.ones(5)/5,'valid')));T0=t[0]+(k0+.5)/nb*P;depth=np.percentile(allm,90)-allm[k0]
    # main eclipse per sector: shift, depth and width against the average shape
    x=(ph-(k0+.5)/nb+.5)%1-.5;lv=np.percentile(allm,90);half=np.where(np.roll(allm,nb//2-k0)<lv-.5*depth)[0];w1=max(len(half),3)/nb;W=min(2.2*w1,.45);sel=np.abs(x)<W;n2=61;cc=(np.arange(n2)+.5)/n2*2*W-W;shp=fold((x[sel]+W)/(2*W)*.999999,f[sel],n2);gg=np.isfinite(shp);TT=[]
    for q in S:
        m=sel&(s==q)
        if gg.sum()<40 or m.sum()<200:continue
        F=lambda dx,wd:np.interp((x[m]-dx)/wd,cc[gg],shp[gg]);best=None;d0,wd0,sd,sw=0.,1.,.04*w1*4,.08
        for it in range(6):
            for dx in d0+np.linspace(-1,1,7)*sd:
                for wd in wd0+np.linspace(-1,1,5)*sw:
                    X=np.c_[np.ones(m.sum()),F(dx,wd)-lv];cf,*_=np.linalg.lstsq(X,f[m],rcond=None);r=f[m]-X@cf;v=np.sum(np.clip(np.abs(r),0,4*np.median(np.abs(r))+1e-9)**2)
                    if best is None or v<best[0]:best=(v,dx,wd,cf[1])
            d0,wd0=best[1],best[2];sd/=2.2;sw/=2.2
        TT.append((int(q),float(np.mean(t[m])),best[1]*P*86400,best[3],best[2]))
    os.makedirs(out+'/times',exist_ok=True)
    with open(f'{out}/times/{tic}.csv','w') as h:
        h.write('sector,btjd,late_s,depth_ratio,width_ratio\n');[h.write('%d,%.3f,%.1f,%.4f,%.4f\n'%r) for r in TT]
    # what is left without the pair, 10-minute bins
    Tb,Yb,Wb,Sb=[],[],[],[]
    for r in range(2):                                   # second round: per-sector time shift put in
        Tb,Yb,Wb,Sb=[],[],[],[]
        for q in S:
            m=s==q;sh=next((a[2]/86400 for a in TT if a[0]==q),0.) if r else 0.;p2=((t[m]-sh-t[0])/P)%1;b2=np.minimum((p2*nb).astype(int),nb-1);M=fold(p2,f[m],nb) if np.ptp(t[m])/P>=5 else allm.copy();h=np.isfinite(M)
            M=np.interp(p2,np.r_[c[h]-1,c[h],c[h]+1],np.r_[M[h],M[h],M[h]]) if h.sum()>nb*.5 else allm[b2];y=f[m]-M;mad=np.array([1.48*np.median(np.abs(y[b2==k]-np.median(y[b2==k]))) if (b2==k).sum()>5 else np.nan for k in range(nb)]);g0=np.nanmedian(mad);mad=np.where(np.isfinite(mad),np.maximum(mad,.7*g0),3*g0);w=1/mad[b2]**2
            tt=t[m];k=np.floor((tt-tt[0])/B).astype(int);n=k.max()+1;sw=np.bincount(k,w,n);yb=np.bincount(k,w*y,n)/np.maximum(sw,1e-30);cn=np.bincount(k,minlength=n);ok=cn>=2;tb=tt[0]+(np.arange(n)+.5)*B;z=np.interp(tb,tb[ok],yb[ok]);z=(z-median_filter(z,int(1.5/B)|1,mode='nearest'))[ok];sg=1.48*np.median(np.abs(z))+1e-9;g2=z<4*sg;Tb.append(tb[ok][g2]);Yb.append(z[g2]);Wb.append(sw[ok][g2]/np.median(sw[ok][g2])/sg**2)
    t2,y2,w2=map(np.concatenate,(Tb,Yb,Wb));gp=np.r_[0,np.flatnonzero(np.diff(t2)>60)+1,len(t2)];bl=[(gp[i],gp[i+1]) for i in range(len(gp)-1) if gp[i+1]-gp[i]>1500];L=max(np.ptp(t2[a:b]) for a,b in bl);PP=1/np.arange(1/min(25,L/2.5),1/.3,.045/L);r={}
    def coarse(a,b):
        k=np.floor((t2[a:b]-t2[a])*48).astype(int);n=k.max()+1;W_=np.bincount(k,w2[a:b],n);h=W_>0;return (np.bincount(k,w2[a:b]*t2[a:b],n)/np.maximum(W_,1e-300))[h],(np.bincount(k,w2[a:b]*y2[a:b],n)/np.maximum(W_,1e-300))[h],W_[h]
    HB=[coarse(*b) for b in bl];bad=np.zeros(len(PP),bool)
    for k in range(1,16):
        for j in range(1,9):bad|=np.abs(PP/(P*k/j)-1)<max(.003,.3*P*k/j/L)
    tot=np.zeros(len(PP))
    for th,yh,wh in HB:o=bls(th,yh,wh,PP);m=np.median(o[:,0]);sg=1.48*np.median(np.abs(o[:,0]-m))+1e-9;tot+=np.clip((o[:,0]-m)/sg,0,None)**2
    tot[bad]=0;res=[];span=np.ptp(t2)
    for _ in range(3):
        i=int(np.argmax(tot));p=PP[i]
        if tot[i]<=0:break
        tot=np.where(np.abs(PP/p-1)<.02,0,tot);w0=.12*p/L*p*2;G=np.arange(p-w0,p+w0,.024*p/span)
        if len(G)>6000:G=G[np.linspace(0,len(G)-1,6000).astype(int)]
        o=bls(t2,y2,w2,G);u=bls(t2,-y2,w2,G);j=int(np.argmax(o[:,0]));pb=G[j];hh=((t2-o[j,1]+pb/2)%pb)-pb/2;q=np.abs(hh)<o[j,2]/2;E=np.unique(np.round((t2[q]-o[j,1])/pb));de=[]
        for e in E:
            v=q&(np.round((t2-o[j,1])/pb)==e);l=(np.abs(t2-(o[j,1]+e*pb))<1.)&(np.abs(hh)>o[j,2]*.75)
            if v.sum()>=4 and l.sum()>=20:de.append(np.median(y2[l])-np.average(y2[v],weights=w2[v]))
        de=np.array(de);sc=float(de.mean()/(de.std(ddof=1)/len(de)**.5)) if len(de)>2 and de.std()>0 else 0.
        res.append((sc,pb,float(o[j,1]),float(o[j,2]),float(de.mean()) if len(de) else 0.,len(de),float((de>0).mean()) if len(de) else 0.,float(o[j,0]/max(u[:,0].max(),1e-9))))
    al=lambda p:min(abs(p/(P*k/j)-1) for k in range(1,16) for j in range(1,9))
    res=sorted([r for r in res if al(r[1])>.003],reverse=True);b=res[0] if res else (0,)*8;A=np.array([a[1:] for a in TT]) if len(TT)>2 else np.zeros((0,4));lead=b[0]>9 and b[5]>=4 and b[6]>.75 and b[7]>1.4
    d=dict(tic=tic,ra=row['ra'],dec=row['dec'],tmag=row['tmag'],P_pair='%.7f'%P,T0_pair='%.5f'%T0,depth_pair='%.4f'%depth,sectors=len(S),lead=int(lead),P_extra='%.6f'%b[1],T0_extra='%.4f'%b[2],dur_extra_h='%.1f'%(b[3]*24),depth_extra_pct='%.4f'%(100*b[4]),score='%.1f'%b[0],dips=b[5],share_down='%.2f'%b[6],against_upside_down='%.2f'%b[7],late_range_s='%.0f'%(np.ptp(A[:,1]) if len(A) else 0),depth_range='%.4f'%(np.ptp(A[:,2]) if len(A) else 0),width_range='%.4f'%(np.ptp(A[:,3]) if len(A) else 0),vsx='',note='')
    if lead:
        try:
            u=f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&-c={row['ra']}{float(row['dec']):+.6f}&-c.rs=180&-out=Name,Type,Period,_r&-sort=_r&-out.max=300";q=[l.split('\t') for l in requests.get(u,timeout=60).text.split('\n') if l and not l.startswith('#')][3:];hit=[]
            for v in q:
                try:pv=float(v[2])
                except Exception:continue
                if any(abs(b[1]/(pv*k)-1)<.002 for k in(.25,1/3,.5,2/3,1,1.5,2,3,4)):hit.append(f"{v[0].strip()} {v[1].strip()} P{pv:.5f} at {float(v[3]):.0f}arcsec")
            d['vsx']=' / '.join(hit[:3]) or 'no match'
        except Exception:d['vsx']='VSX not reached'
        import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;os.makedirs(out+'/png',exist_ok=True);fig,a=plt.subplots(1,3,figsize=(21,6))
        a[0].plot(np.r_[c,c+1],100*np.r_[allm,allm],'.-');a[0].set_title(f'TIC {tic} known pair, {P:.5f} d (percent)')
        for ax,pf in((a[1],b[1]),(a[2],2*b[1])):
            h=((t2-b[2])/pf+.25)%1;m=np.array([np.average(y2[(h*120).astype(int)==k],weights=w2[(h*120).astype(int)==k]) if ((h*120).astype(int)==k).sum()>2 else np.nan for k in range(120)]);ax.plot((np.arange(120)+.5)/120-.25,100*m,'o-',ms=3);ax.set_title(f'left over, folded on {pf:.5f} d (percent), score {b[0]:.0f}')
        fig.tight_layout();fig.savefig(f'{out}/png/{tic}.png',dpi=55);plt.close(fig)
    return d
def safe(a):
    try:return star(*a)
    except Exception as e:return dict(tic=a[0]['tic'],note='error '+repr(e)[:90])
K='tic ra dec tmag P_pair T0_pair depth_pair sectors lead P_extra T0_extra dur_extra_h depth_extra_pct score dips share_down against_upside_down late_range_s depth_range width_range vsx note'.split()
if __name__=='__main__':
    src,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);out=sys.argv[4] if len(sys.argv)>4 else f'hunt_{k}';os.makedirs(out,exist_ok=True);lib();rows=[r for i,r in enumerate(csv.DictReader(open(src))) if i%n==k-1];fn=out+'/leads.csv';done={r['tic'] for r in csv.DictReader(open(fn))} if os.path.exists(fn) else set()
    if not os.path.exists(fn):open(fn,'w').write(','.join(K)+'\n')
    J=[]
    for r in rows:
        if r['tic'] in done:continue
        S=[x.split(':') for x in r.pop('files').split(' ')];r['urls']=[f"mast:TESS/product/tess{a}-s{int(b):04d}-{int(r['tic']):016d}-{c}-s_lc.fits" for b,a,c in S];J.append((r,out))
    print(len(rows),'stars in this slice,',len(J),'to do',flush=True);t=time.time()
    with Pool(2) as p,open(fn,'a',newline='') as h:
        w=csv.DictWriter(h,K,extrasaction='ignore')
        for i,d in enumerate(p.imap_unordered(safe,J)):
            w.writerow(d);h.flush()
            if str(d.get('lead'))=='1':print('LEAD',d['tic'],'pair',d['P_pair'],'extra',d['P_extra'],'d, depth',d['depth_extra_pct'],'% score',d['score'],'|',d['vsx'],flush=True)
            if i%25==24:print(i+1,'done in',round((time.time()-t)/60,1),'min',flush=True)
