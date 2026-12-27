import sys;sys.path.insert(0,'code')
import numpy as np,pickle
from scipy.ndimage import median_filter
from scipy.optimize import least_squares
from quad1 import pr
from pix import centre
import cut_lc
O=pickle.load(open('out/k3087.pkl','rb'));ra,de=222.82988,-49.72345
def loc(s,c,w0=.14,win=.75):
    T,y,P,xy,w,_,_=O[s];ex=np.median(np.diff(T));k=(abs(T-c)<win)
    x,z=T[k]-c,y[k]
    if (abs(x)<w0*.7).sum()<4 or (x<-w0).sum()<4 or (x>w0).sum()<4:return None
    B=np.stack([np.ones(len(x)),x,x*x,x**3],1);b=None
    def r(v):
        m=v[1]*pr(x,v[0],v[2],v[3],ex);q=np.linalg.lstsq(B,z+m,rcond=None)[0];return z+m-B@q
    for s0 in(-.1,-.03,.03,.1):
        f=least_squares(r,[s0,.02,w0,1.6],bounds=([-.3,-.02,.05,.7],[.3,.3,.3,6]),x_scale=[.02,.01,.03,1])
        if b is None or f.cost<b.cost:b=f
    sg=np.sqrt(2*b.cost/(len(x)-8));C=np.linalg.pinv(b.jac.T@b.jac)*sg**2;e=np.sqrt(np.diag(C));return c+b.x[0],e[0],b.x[1]*100,e[1]*100,b.x[2]*48,e[2]*48
S={11:[1600.2,1601.7,1605.82,1617.0,1618.15,1622.25,1622.55],38:[2337.25,2341.35,2342.85,2345.45,2348.4,2349.6,2353.7,2354.05,2357.8,2359.6]}
R=[]
for s,cs in S.items():
    for c in cs:
        o=loc(s,c,win=.75 if c not in(1622.25,1622.55,2353.7,2354.05) else .75);R.append((s,*o)) if o else None
        if o:print(s,'%.4f+-%.4f depth %.2f+-%.2f%% length %.1f+-%.1f h'%o)
# place on the sky of the early dips
for s,cs in S.items():
    T,y,P,xy,w,_,_=O[s];M=0;V=0
    for c in cs:
        i=abs(T-c)<.06;o=(abs(T-c)>.2)&(abs(T-c)<.5)
        if i.sum()<2 or o.sum()<8:continue
        M=M+P[o].mean(0)-P[i].mean(0);V=V+P[o].var(0)*(1/i.sum()+1/o.sum())
    q,e=centre(M,np.sqrt(V)+1e-6);a,d=w.all_pix2world(q[1],q[2],0);print('s%d dips come from E %+.1f N %+.1f arcsec (+-%.1f)'%(s,(float(a)-ra)*np.cos(np.radians(de))*3600,(float(d)-de)*3600,e[1]*21))
np.save('out/k3087_dips.npy',np.array(R))
# late sectors: any dip of 2 to 12 h? best box depth at every time, on light flattened by a 1.5-day running median
PA,PB=8.2186,11.167;rng=np.random.default_rng(1)
def flat(s,add=None):
    T,y,P,xy,w,t,z=O[s];z=z.copy()
    if add is not None:z*=1-add(t)
    e=np.r_[0,np.flatnonzero(np.diff(t)>.25)+1,len(t)];out=np.full(len(t),np.nan)
    for a,b in zip(e[:-1],e[1:]):
        if b-a<20:continue
        # cut at jumps
        m=median_filter(z[a:b],int(1.5*48)|1,mode='nearest');out[a:b]=z[a:b]/m
    return t,out
def box(t,z,hs=(2,4,7,11)):
    B=np.zeros(len(t));
    for h in hs:
        n=max(3,int(h*2));k=np.ones(n)/n;g=np.nan_to_num(1-z);v=np.convolve(g,k,'same');good=np.convolve(np.isfinite(z)*1.,k,'same')>.8;v[~good]=0;B=np.maximum(B,v)
    return B
W=[]
for s in(65,102,103):
    t,z=flat(s);B=box(t,z);sc=1.48*np.nanmedian(abs(z-1));j=np.argsort(-B)[:400];pk=[]
    for q in j:
        if all(abs(t[q]-p)>.5 for p,_ in pk):pk.append((t[q],B[q]))
        if len(pk)==4:break
    print('s%d scatter %.2f%% per half hour; strongest dips'%(s,100*sc),[(round(a,2),round(100*b,2)) for a,b in pk]);W.append((t,z))
# watched part of each cycle: times with a full 5 hours of data around them
g=[]
for t,z in W:g+=[x for x in np.arange(t[0],t[-1],.02) if (abs(t-x)<.1).sum()>=8 and (np.isfinite(z[abs(t-x)<.1])).all()]
g=np.array(g)
for n,P in(('A',PA),('B',PB)):
    for m,sel in(('2023',g<3200),('2026',g>4000),('all',g>0)):
        h=np.unique(((g[sel]/P)%1*200).astype(int));f=np.zeros(200,bool);f[h]=1;print('pair',n,m,'watched %.0f%% of the cycle; both halves missed %.0f%%'%(100*f.mean(),100*((~f)&(~np.roll(f,100))).mean()),end=' | ')
    print()
# plant dips: 1/5 of early main depth of B (9%) and of A (1.2%)
for n,dep in(('B/5',.018),('A/5',.0025),('A full',.012),('A half',.006)):
    c=0;N=0
    for q in range(300):
        x=rng.choice(g);s=65 if x<3200 else 102 if x<4152 else 103;t,z=flat(s,lambda T:dep*pr(T,x,.14,1.6,1/48));B=box(t,z);thr={65:.004,102:.004,103:.004}[s];k=abs(t-x)<.12;c+=B[k].max()>thr;N+=1
    print('planted',n,'%.2f%% deep: found %d of %d (threshold 0.4%% in a box)'%(100*dep,c,N))
