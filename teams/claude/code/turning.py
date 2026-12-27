# Orbits that turn (apsidal motion), measured from the gap between main and second eclipse.
# RULE, written before running (24 Dec 2026, 22:46 Brussels):
#  1. Stars: every pair of our two samples with both eclipses timed in at least 6 sectors that span at least 1,000 days.
#  2. D = (second - main) minus its average, per sector. A third star shifts both eclipses together, so it drops out. Fit D = constant + rate x time, extra scatter added until chi2 per point is 1, error also from resampling sectors (the larger one counts).
#  3. Stretch: e cos w from the average gap, e sin w from the widths of the two eclipses at half depth, (w2-w1)/(w2+w1). Stretched means: the gap differs from half an orbit by more than 0.0015 orbits.
#  4. TURNING: rate / error > 5, and > 4 with any single sector left out. Round orbits are the control: their rates should scatter around zero with the claimed errors.
#  5. Relativity: turn per orbit = 6 pi G M / (a c^2 (1-e^2)). Compared for total masses of 1.5 to 4 Suns. Tides add to it for close pairs (period under about 4 days). Starspots can fake a rate, so stars with visible spots and round orbits show how large that gets.
import sys,json,csv,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import shared as sh
from multiprocessing import Pool
from scipy.optimize import brentq
G_=6.6743e-11;MS=1.98847e30;c_=2.99792458e8
def wid(tic,r):
    """width at half depth of both eclipses (h) and depths, from all sectors folded on each sector's own clock"""
    z=dict(np.load(f'/home/claude/tess/lc/{tic}.npz'));t,f,s=z['t'],z['f'],z['s'];ok=np.isfinite(t)&np.isfinite(f);t,f,s=t[ok],f[ok],s[ok];P,T0,cs=r['P'],r['T0'],r['cs'];o={}
    for k,c0 in(('pri',0.),('sec',cs)):
        a=np.array(r[k]);W=max(3.2*r['hw']/24,.06);W=min(W,.2*P);X,Y=[],[]
        for q in np.unique(a[:,0]):
            b=a[a[:,0]==q];sh_=np.average(b[:,2]-(T0+c0+b[:,1]*P),weights=1/b[:,3]**2);m=s==q;x=(t[m]-T0-c0-sh_+P/2)%P-P/2;g=np.abs(x)<W;X.append(x[g]);Y.append(f[m][g])
        x=np.concatenate(X);y=np.concatenate(Y);n=121;i=np.minimum(((x+W)/(2*W)*n).astype(int),n-1);m=np.array([np.median(y[i==j]) if (i==j).sum()>5 else np.nan for j in range(n)]);c=(np.arange(n)+.5)/n*2*W-W;g=np.isfinite(m);out=g&(np.abs(c)>1.25*r['hw']/24)
        if out.sum()<8:out=g&(np.abs(c)>.8*W)
        p=np.polyfit(c[out],m[out],2);d=np.polyval(p,c)-m;d=np.where(g,d,0);k0=np.nanargmax(np.convolve(d,np.ones(3)/3,'same'));dep=np.convolve(d,np.ones(3)/3,'same')[k0];a1=k0
        while a1>0 and d[a1]>dep/2:a1-=1
        b1=k0
        while b1<n-1 and d[b1]>dep/2:b1+=1
        L=np.interp(dep/2,[d[a1],d[a1+1]],[c[a1],c[a1+1]]);R=np.interp(-dep/2,[-d[b1-1],-d[b1]],[c[b1-1],c[b1]]);o[k]=((R-L)*24,dep)
    return o
def one(tic):
    try:
        st,r=sh.R[int(tic)]
        if not r or len(r['sec'])<8:return None
        p,s=np.array(r['pri']),np.array(r['sec']);P,T0,cs=r['P'],r['T0'],r['cs'];T,D,E,Q=[],[],[],[]
        for q in np.unique(p[:,0]):
            a,b=p[p[:,0]==q],s[s[:,0]==q]
            if len(a)<2 or len(b)<2:continue
            def mean(z,c0):
                o=(z[:,2]-T0-c0-z[:,1]*P)*86400;e=np.hypot(z[:,3]*86400,2);m=np.median(o);k=np.abs(o-m)<5*np.maximum(e,1.48*np.median(np.abs(o-m))+1);o,e=o[k],e[k];v=np.average(o,weights=1/e**2);x=np.sqrt(1/np.sum(1/e**2));ch=np.sum(((o-v)/e)**2)/max(len(o)-1,1);return v,x*np.sqrt(max(ch,1))
            va,ea=mean(a,0);vb,eb=mean(b,cs);T.append(a[:,2].mean());D.append(vb-va);E.append(np.hypot(np.hypot(ea,eb),2.));Q.append(q)
        T,D,E=map(np.array,(T,D,E))
        if len(T)<6 or np.ptp(T)<1000:return None
        def fit(T,D,E,j):
            w=1/(E**2+j**2);x=(T-T0r)/365.25;X=np.c_[np.ones(len(T)),x];C=np.linalg.inv((X*w[:,None]).T@X);b=C@(X.T@(w*D));return b,np.sqrt(np.diag(C)),D-X@b
        T0r=np.average(T,weights=1/E**2);j=0.
        for _ in range(30):b,e,res=fit(T,D,E,j);x2=np.sum(res**2/(E**2+j**2))/max(len(T)-2,1);j=np.sqrt(max(j**2+(x2-1)*np.mean(E**2+j**2)*.5,0))
        rng=np.random.default_rng(0);B=[]
        for _ in range(400):
            k=rng.integers(0,len(T),len(T))
            if len(np.unique(k))>3 and np.ptp(T[k])>.5*np.ptp(T):B.append(fit(T[k],D[k],E[k],j)[0][1])
        er=max(e[1],1.48*np.median(np.abs(np.array(B)-np.median(B))));lo=min(abs(fit(np.delete(T,k),np.delete(D,k),np.delete(E,k),j)[0][1])/er for k in range(len(T)))
        gap=(cs*86400+b[0])/86400/P-.5;w=wid(tic,r);w1,w2=w['pri'][0],w['sec'][0];es=(w2-w1)/(w2+w1);ec=np.pi/2*gap
        # exact: iterate e cos w for the true gap with given e sin w
        def gapf(ecw):
            e=np.hypot(ecw,es);om=np.arctan2(es,ecw)
            def M(nu):Ea=2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(nu/2));return Ea-e*np.sin(Ea)
            return ((M(1.5*np.pi-om)-M(.5*np.pi-om))/(2*np.pi))%1-.5
        try:ec=brentq(lambda v:gapf(v)-gap,max(-.95,ec-.3),min(.95,ec+.3))
        except Exception:pass
        e_=float(np.hypot(ec,es));om=float(np.degrees(np.arctan2(es,ec)));h=1e-4      # change of the gap per radian of turning
        def g2(om):
            def M(nu):Ea=2*np.arctan(np.sqrt((1-e_)/(1+e_))*np.tan(nu/2));return Ea-e_*np.sin(Ea)
            return ((M(1.5*np.pi-om)-M(.5*np.pi-om))/(2*np.pi))%1
        dg=(g2(np.radians(om)+h)-g2(np.radians(om)-h))/(2*h) if e_<.95 else np.nan
        turn=b[1]/(dg*P*86400);eturn=er/abs(dg*P*86400)      # rad per year
        def gr(M):a=(G_*M*MS*(P*86400)**2/(4*np.pi**2))**(1/3);return 6*np.pi*G_*M*MS/(a*c_**2*(1-e_**2))*365.25/P
        return dict(tic=str(tic),P=P,n=len(T),span=float(np.ptp(T)/365.25),gap=float(gap),rate=float(b[1]),err=float(er),jit=float(j),drop=float(lo),w1=float(w1),w2=float(w2),d1=float(w['pri'][1]),d2=float(w['sec'][1]),e=e_,om=om,turn=float(np.degrees(turn)),eturn=float(np.degrees(eturn)),gr2=float(np.degrees(gr(2.))),gr15=float(np.degrees(gr(1.5))),gr4=float(np.degrees(gr(4.))),T=T.tolist(),D=D.tolist(),E=E.tolist())
    except Exception as x:return dict(tic=str(tic),err_=repr(x)[:90])
if __name__=='__main__':
    K=[str(k) for k,(st,r) in sh.R.items() if r]
    with Pool(2) as p:R=[r for r in p.map(one,K,chunksize=4) if r]
    bad=[r for r in R if 'err_' in r];R=[r for r in R if 'P' in r];json.dump(R,open('data/turning.json','w'));print(len(R),'pairs judged, errors',len(bad),bad[:2]);rd=[r for r in R if abs(r['gap'])<.0015];z=np.array([r['rate']/r['err'] for r in rd]);print('round orbits',len(rd),': rate/error scatter (robust) %.2f, beyond 5: %d, beyond 3: %d; typical error %.2f s per year'%(1.48*np.median(np.abs(z-np.median(z))),(abs(z)>5).sum(),(abs(z)>3).sum(),np.median([r['err'] for r in rd])))
    S=[r for r in R if abs(r['gap'])>=.0015];S.sort(key=lambda r:-abs(r['rate']/r['err']));print('stretched orbits',len(S))
    for r in S[:60]:print('%10s P %6.3f e %.3f w %4.0f gap %+.4f n %2d %.1fy | rate %+7.2f +- %5.2f s/yr (%.0f, drop %.0f) jit %.0f | turning %+.4f +- %.4f deg/yr | relativity %.4f (%.4f-%.4f) ratio %.1f'%(r['tic'],r['P'],r['e'],r['om'],r['gap'],r['n'],r['span'],r['rate'],r['err'],abs(r['rate']/r['err']),r['drop'],r['jit'],r['turn'],r['eturn'],r['gr2'],r['gr15'],r['gr4'],r['turn']/r['gr2']))
