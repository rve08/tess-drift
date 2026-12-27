# ASAS-SN light of one star: nightly, per camera and band; then a search for a dip anchored on Gaia's faint moment
import csv,numpy as np
def asas(k,D='/home/claude/rv/le/as/'):
    R=[r for r in csv.DictReader(l for l in open(f'{D}{k}.csv') if l[0]!='#') if r['detected'] in('1','True') and r['quality'] in('0','1','G')]
    ap=[r['aperture'] for r in R];a=max(set(ap),key=ap.count);R=[r for r in R if r['aperture']==a]
    t=np.array([float(r['bjd'])-2457000 for r in R]);m=np.array([float(r['mag']) for r in R]);e=np.array([float(r['mag_err']) for r in R]);c=np.array([r['camera']+r['band']+r['field'] for r in R]);y=10**(-.4*m);f=np.full(len(t),np.nan)
    for q in set(c):   # level of each camera: running median over 60 nights either side
        i=np.where(c==q)[0]
        if len(i)<40: continue
        i=i[np.argsort(t[i])];x,z=t[i],y[i];lo=np.searchsorted(x,x-45);hi=np.searchsorted(x,x+45)
        f[i]=[z[j]/np.median(z[a_:b_]) if b_-a_>12 else np.nan for j,(a_,b_) in enumerate(zip(lo,hi))]
    k=np.isfinite(f)&(e<.1);t,f,c=t[k],f[k],c[k];B={}
    s={q:max(1.48*np.median(abs(f[c==q]-1)),.004) for q in set(c)}
    for x,z,q in zip(t,f,c): B.setdefault((round(x*8),q),[]).append((x,z))
    O=np.array([(np.mean([a[0] for a in v]),np.median([a[1] for a in v]),s[q]*np.sqrt(1/len(v)+.35)) for (n,q),v in B.items()]);return O[np.argsort(O[:,0])]
def score(O,T0,P,h):   # weighted mean depth and its signal inside +-h days of T0+nP
    x=(O[:,0]-T0+P/2)%P-P/2;i=abs(x)<h;w=1/O[i,2]**2
    if i.sum()<2: return 0,0,i.sum()
    d=np.sum(w*(1-O[i,1]))/w.sum();return d,d*np.sqrt(w.sum()),i.sum()
