import sys,csv,io,requests,time,numpy as np
from astropy.time import Time
def get(ra,dec,rad=1.5):
    for k in range(4):
        try:
            r=requests.get('https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves',params=dict(POS=f'CIRCLE {ra} {dec} {rad/3600:.6f}',FORMAT='CSV',BAD_CATFLAGS_MASK=32768),timeout=180)
            if r.ok and r.text.startswith('oid'):break
        except Exception as x:print(repr(x)[:80])
        time.sleep(4)
    R=list(csv.DictReader(io.StringIO(r.text)));o={}
    for x in R:o.setdefault((x['filtercode'],x['oid']),[]).append((float(x['hjd']),float(x['mag']),float(x['magerr'])))
    T,Y,E,B=[],[],[],[]
    for (b,oid),L in o.items():
        a=np.array(L)
        if len(a)<20:continue
        m=np.median(a[:,1]);T.append(Time(a[:,0],format='jd',scale='utc').tdb.jd-2457000);Y.append(a[:,1]-m);E.append(a[:,2]);B+= [b]*len(a)
    return np.concatenate(T),np.concatenate(Y),np.concatenate(E),np.array(B)
def test(t,y,e,P,t0,dur):
    """dip depth (mag) at the TESS phase versus the same measurement at 2000 random phases"""
    x=((t-t0+P/2)%P)-P/2
    def dep(z):
        i=np.abs(z)<dur/2;o=np.abs(z)>dur
        return (np.average(y[i],weights=1/e[i]**2)-np.average(y[o],weights=1/e[o]**2),i.sum()) if i.sum()>=3 else (np.nan,i.sum())
    d,n=dep(x);rng=np.random.default_rng(0);R=np.array([dep(((t-t0-s+P/2)%P)-P/2)[0] for s in rng.uniform(dur*1.5,P-dur*1.5,2000)]);R=R[np.isfinite(R)];return d,n,np.mean(R>=d),R.std()
if __name__=='__main__':
    ra,dec,P,t0,dur=map(float,sys.argv[1:6]);t,y,e,b=get(ra,dec);print('ZTF points',len(t),{k:int((b==k).sum()) for k in set(b)},'BTJD %.0f to %.0f'%(t.min(),t.max()))
    for q in (P,2*P,P/2):
        for off,nm in((0,'main'),(q/2,'half a turn later')):
            d,n,p,s=test(t,y,e,q,t0+off,dur);print('P=%.5f %-18s depth %.3f mag from %d points, chance %.4f (scatter of random phases %.3f)'%(q,nm,d,n,p,s))
    # free search near the TESS period, and anywhere
    from ctypes import CDLL
    import importlib;sys.path.insert(0,'claude');import second as S
    w=1/(e**2+.01**2);yy=-y
    PP=1/np.arange(1/12,1/.4,.02/np.ptp(t));o=S.bls(t,yy,w,PP,(.08,.12,.16));m=np.median(o[:,0]);k=np.argsort(-o[:,0])[:400];seen=[]
    for i in k:
        if all(abs(PP[i]/s-1)>.002 for s in seen):seen.append(PP[i]);print('   blind ZTF search: P=%.5f score %.1f (typical %.1f) depth %.3f t0=%.4f'%(PP[i],o[i,0],m,o[i,3],o[i,1]))
        if len(seen)==5:break
    np.savez('/tmp/ztf_last.npz',t=t,y=y,e=e,b=b)
