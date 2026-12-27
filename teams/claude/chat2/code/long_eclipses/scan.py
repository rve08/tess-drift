# step 1-3 of RULE_gaia_to_tess.md for one star
import sys,csv,json,glob,os,warnings,numpy as np;warnings.filterwarnings('ignore')
from astropy.io import fits
from scipy.ndimage import median_filter
W='/home/claude/rv/g2t/';G={r['gaia_dr4']:r for r in csv.DictReader(open(W+'list.csv'))};T=json.load(open(W+'tic.json'))
def load(tic):
    O={}
    for f in sorted(glob.glob(f'{W}lc/{tic}/*.fits')):
        n=os.path.basename(f)[:-5].split('_');h=fits.open(f);d=h[1].data;q=np.array(d['QUALITY']);q=q&~4096 if n[1]=='QLP' else q;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);k=np.isfinite(t+y)&(q==0)
        if k.sum()<200: continue
        t,y=t[k],y[k]/np.median(y[k]);ex=int(n[2])
        if ex<1800: b=np.floor(t*48).astype(int);u,i=np.unique(b,return_inverse=True);m=np.bincount(i);kk=m>.4*m.max();t,y=(np.bincount(i,t)/m)[kk],(np.bincount(i,y)/m)[kk]
        O[int(n[0][1:])]=(t,y,n[1],h[1].header.get('CROWDSAP'))
    return O
def flat(t,y,P,mids,dur):   # trend from light outside the eclipse phases; window at least 1.2 d
    m=np.ones(len(t),bool)
    for a in mids: m&=abs((t-a+P/2)%P-P/2)>.75*dur
    if m.sum()<60: return None
    win=max(.6,1.6*dur);o=np.full(len(t),np.nan);tm,ym=t[m],y[m]
    for i,x in enumerate(t):
        k=abs(tm-x)<win
        if k.sum()>9 and (tm[k]<x).any() and (tm[k]>x).any() or k.sum()>18: o[i]=np.median(ym[k])
    return y/o
def fold(X,P,a,dur,off=0):   # depth per eclipse near phase a; X = list of (t, f)
    D=[]
    for t,f in X:
        c=np.round((t-a)/P);x=t-a-c*P
        for n in np.unique(c[abs(x)<dur*.3]):
            i=(c==n)&(abs(x)<dur*.3)&np.isfinite(f)
            if i.sum()>=max(1,.5*.6*dur*48): D.append((t[i].mean(),1-f[i].mean(),i.sum()))
    return np.array(D)
