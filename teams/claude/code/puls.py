# A second clock: pulsations in the light left over after removing the pair.
# RULE, written before looking (24 Dec 2026, 22:12):
#  1. Remove the pair (phase-folded median per sector, or all sectors if a sector holds < 5 orbits), full 2-min cadence. Moments with more than 1.6x the usual scatter (inside eclipses) are left out.
#  2. Average the power spectra of all sectors, 3 to 200 cycles per day. PULSATION: amplitude > 6x the local noise level, further than 1.5/27 per day from every multiple of the pair's frequency (up to 80x).
#  3. Clock test only for modes that reach amplitude > 6 sigma in at least 7 sectors. Delay = phase shift / (2 pi f), one constant and one slope free per mode.
#  4. Compare with the eclipse delays of the same star: delay = k x eclipse delay. k = +1: the pulsating star belongs to the pair. k < 0: it is the third star. k = 0: it has nothing to do with it.
#  5. Control: the same fit with the eclipse delays of other stars and with the star's own delays in shuffled order. A result counts if it beats 99% of both.
import sys,json,csv,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import shared as sh
from multiprocessing import Pool
def left(tic):
    r,ck=sh.clock(tic);z=dict(np.load(f'/home/claude/tess/lc/{tic}.npz'));P=ck['p'][1];T0=ck['p'][0];oc=ck['p'][2];t,f,s=z['t'],z['f'],z['s'];ok=np.isfinite(t)&np.isfinite(f);t,f,s=t[ok],f[ok],s[ok]
    nb=int(np.clip(P/(4/1440),60,500));ph=np.empty(len(t))
    for q in np.unique(s):m=s==q;ph[m]=((t[m]-T0-oc.get(q,0)/86400)/P)%1
    bi=np.minimum((ph*nb).astype(int),nb-1);c=(np.arange(nb)+.5)/nb
    def model(m):
        i=bi[m];o=np.argsort(i,kind='stable');i,y=i[o],f[m][o];e=np.searchsorted(i,np.arange(nb+1));md=np.array([np.median(y[a:b]) if b-a>3 else np.nan for a,b in zip(e[:-1],e[1:])]);g=np.isfinite(md);return np.interp(ph,np.r_[c[g]-1,c[g],c[g]+1],np.r_[md[g],md[g],md[g]]) if g.sum()>nb*.5 else None
    allm=None;out=[]
    for q in np.unique(s):
        m=s==q
        if m.sum()<5000:continue
        M=model(m) if np.ptp(t[m])/P>=5 else None
        if M is None:
            if allm is None:allm=model(np.ones(len(t),bool))
            if allm is None:continue
            M=allm
        y=f[m]-M[m];i=bi[m];sc=np.array([1.48*np.median(np.abs(y[i==k]-np.median(y[i==k]))) if (i==k).sum()>5 else np.nan for k in range(nb)]);g0=np.nanmedian(sc);w=np.where(np.isfinite(sc)&(sc<1.6*g0),1.,0.)[i]
        tt=t[m];k=np.floor((tt-tt[0])*8).astype(int);n=k.max()+1       # take out slow drifts: 3-hour means, interpolated
        cn=np.bincount(k,w,n);b=np.bincount(k,w*y,n)/np.maximum(cn,1e-9);g=cn>10;x=np.where(g)[0];y=y-np.interp((tt-tt[0])*8-.5,x,b[x]) if len(x)>5 else y
        w=w*(np.abs(y)<5*g0);out.append((int(q),tt,y,w,float(g0)))
    return out,P
NF=2**17
def spec(R):
    F=None;K=0
    for q,t,y,w,g0 in R:
        i=np.round((t-t[0])*720).astype(int);n=i.max()+1
        if n>NF:continue
        a=np.zeros(NF);a[i]=y*w;p=np.abs(np.fft.rfft(a))**2*4/max(w.sum(),1)**2;F=p if F is None else F+p;K+=1
    f=np.fft.rfftfreq(NF,1/720);return f,np.sqrt(F/K),K
def modes(tic,nmax=8):
    try:
        R,P=left(tic);f,A,K=spec(R);from scipy.ndimage import median_filter
        noise=median_filter(A,int(3/(f[1]))|1);g=(f>4)&(f<200);sn=A/noise;fo=1/P;d=np.abs(f/fo-np.round(f/fo))*fo;g&=~((d<.056)&(f/fo<80));out=[];s=np.where(g,sn,0)
        for _ in range(nmax):
            i=int(np.argmax(s))
            if s[i]<2.2:break       # averaged spectra: noise is ~1 with small scatter; strict cut comes later
            out.append((float(f[i]),float(A[i]),float(sn[i])));s[np.abs(f-f[i])<.09]=0
        return tic,dict(P=P,K=K,modes=out)
    except Exception as e:return tic,dict(err=repr(e)[:80])
if __name__=='__main__':
    T=[str(k) for k,(st,r) in sh.R.items() if r]
    with Pool(2) as p:D=dict(p.imap_unordered(modes,T,chunksize=4))
    json.dump(D,open('data/puls.json','w'));G=[(max(m[2] for m in d['modes']),t) for t,d in D.items() if d.get('modes')];G.sort(reverse=True);print(len(D),'stars, errors',sum('err' in d for d in D.values()),'| with a peak above 6x noise:',sum(g[0]>6 for g in G))
    F={r['tic']:r for r in csv.DictReader(open('/mnt/user-data/outputs/tess-drift/teams/claude/shared/flagged.csv'))}
    for s,t in G[:70]:
        d=D[t];print(t,'P%.2f'%d['P'],'n%d'%d['K'],('FLAGGED pp %ss'%F[t]['peak_to_peak_s']) if t in F else '',' '.join('%.3f:%.2f(%.0f)'%(a,1e3*b,c) for a,b,c in d['modes'][:4]))
