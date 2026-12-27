# Two eclipsing pairs in one point of light: separate both rhythms together, then time each pair sector by sector.
# usage: quad.py TIC P_A P_B out.png    (periods in days)
import sys,json,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude')
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.ndimage import median_filter
def load(tic):
    z=dict(np.load(f'/home/claude/tess/lc/{tic}.npz'));t,f,s=z['t'],z['f'].astype(float).copy(),z['s'];ok=np.isfinite(t)&np.isfinite(f);t,f,s=t[ok],f[ok],s[ok];o=np.argsort(t);t,f,s=t[o],f[o],s[o]
    for q in np.unique(s):m=s==q;f[m]/=np.median(f[m])
    return t,f,s
def tmpl(ph,y,n):
    i=np.minimum((ph*n).astype(int),n-1);o=np.argsort(i,kind='stable');i2,y2=i[o],y[o];e=np.searchsorted(i2,np.arange(n+1));m=np.array([np.median(y2[a:b]) if b>a+2 else np.nan for a,b in zip(e[:-1],e[1:])]);c=(np.arange(n)+.5)/n;g=np.isfinite(m);m=np.interp(c,np.r_[c[g]-1,c[g],c[g]+1],np.r_[m[g],m[g],m[g]]);return m-np.median(m)
def ev(m,ph):n=len(m);c=(np.arange(n)+.5)/n;return np.interp(ph%1,np.r_[c[-1]-1,c,c[0]+1],np.r_[m[-1],m,m[0]])
def trend(t,r,s,w):
    out=np.zeros(len(t))
    for q in np.unique(s):
        m=np.where(s==q)[0];k=np.floor((t[m]-t[m][0])/.02083).astype(int);n=k.max()+1;c=np.bincount(k,minlength=n);b=np.bincount(k,r[m],n)/np.maximum(c,1);g=c>3;x=np.where(g)[0]
        if len(x)<20:continue
        b=np.interp(np.arange(n),x,b[x]);b=median_filter(b,int(w/.02083)|1,mode='nearest');out[m]=np.interp((t[m]-t[m][0])/.02083-.5,np.arange(n),b)
    return out
def split(tic,PA,PB,nA=300,nB=150,it=12,w=1.0,ocA=None,ocB=None):
    t,f,s=load(tic);t0=t[len(t)//2];U=np.unique(s);si=np.searchsorted(U,s);dA=np.zeros(len(U)) if ocA is None else ocA;dB=np.zeros(len(U)) if ocB is None else ocB
    pa=((t-t0-dA[si])/PA)%1;pb=((t-t0-dB[si])/PB)%1;B=np.zeros(len(t));tr=np.ones(len(t))
    for k in range(it):
        A=ev(tmpl(pa,f-B-tr,nA),pa);B_=tmpl(pb,f-A-tr,nB);B=ev(B_,pb);tr=trend(t,f-A-B,s,w)
        r=f-A-B-tr;g=1.48*np.median(np.abs(r));f=np.where(r>6*g,A+B+tr,f)
    return dict(t=t,f=f,s=s,U=U,si=si,t0=t0,A=A,B=B,tr=tr,mA=tmpl(pa,f-B-tr,nA),mB=B_,pa=pa,pb=pb,PA=PA,PB=PB,sc=1.48*np.median(np.abs(f-A-B-tr)))
def timing(D,which,block=None):
    t,s,U=D['t'],D['s'],D['U'];P=D['P'+which];m=D['m'+which];y=D['f']-D['tr']-(D['B'] if which=='A' else D['A']);n=len(m);h=.002
    # smooth template a little so its slope is not noise
    M=np.fft.rfft(m);K=60 if which=='A' else 25;M[K:]=0;m=np.fft.irfft(M,n);out=[]
    base=D['pa' if which=='A' else 'pb']
    def fit(i,tau=0.):
        for _ in range(4):
            ph=base[i]-tau/P;T=ev(m,ph);dT=-(ev(m,ph+h)-ev(m,ph-h))/(2*h)/P;X=np.c_[np.ones(len(i)),T,dT];r=y[i];w=np.ones(len(i),bool)
            for _ in range(2):c=np.linalg.lstsq(X[w],r[w],rcond=None)[0];q=r-X@c;g=1.48*np.median(np.abs(q));w=np.abs(q)<5*g
            step=c[2]/c[1] if abs(c[1])>.1 else 0;tau+=np.clip(step,-.05*P,.05*P)
        return tau,c[1]
    bl=block or max(2*P,1.5)
    for k,q in enumerate(U):
        i=np.where(s==q)[0]
        if len(i)<3000:continue
        a,sc=fit(i);kk=np.floor((t[i]-t[i][0])/bl).astype(int);R=[fit(i[kk==j],a)[0] for j in np.unique(kk) if (kk==j).sum()>.5*bl*720];e=1.25*1.48*np.median(np.abs(np.array(R)-np.median(R)))/np.sqrt(len(R)) if len(R)>3 else np.nan;out.append((int(q),float(np.mean(t[i])),a*86400,e*86400,sc,len(R)))
    return out
if __name__=='__main__':
    tic,PA,PB,png=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4];ocA=ocB=None
    for rep in range(3):
        D=split(tic,PA,PB,ocA=ocA,ocB=ocB);O={}
        for w in 'AB':
            T=timing(D,w);x=np.array([r[1] for r in T]);y=np.array([r[2] for r in T]);e=np.array([r[3] for r in T]);g=np.isfinite(e)&(e>0);c=np.polyfit(x[g]-x.mean(),y[g],1,w=1/np.maximum(e[g],np.median(e[g])*.5))
            if w=='A':PA*=1+c[0]/86400
            else:PB*=1+c[0]/86400
            O[w]=(T,y-np.polyval(c,x-x.mean()))
    print(tic,'P_A %.7f P_B %.7f scatter per 2 min %.4f%%'%(PA,PB,100*D['sc']))
    for w in 'AB':
        T,y=O[w];e=np.array([r[3] for r in T]);print(w,'depth %.3f%%  rms O-C %.1f s, median error %.1f s, chi2 %.1f for %d'%(-100*D['m'+w].min(),np.std(y),np.nanmedian(e),np.nansum((y/e)**2),len(y)-2));print('  ',' '.join('%d:%.0f+-%.0f(%.2f)'%(r[0],o,r[3],r[4]) for r,o in zip(T,y)))
    json.dump(dict(PA=PA,PB=PB,t0=D['t0'],A=[[*r,float(o)] for r,o in zip(*O['A'])],B=[[*r,float(o)] for r,o in zip(*O['B'])],mA=D['mA'].tolist(),mB=D['mB'].tolist()),open(f'data/quad_{tic}.json','w'))
    f,a=plt.subplots(2,2,figsize=(18,10))
    for k,w in enumerate('AB'):
        m=D['m'+w];n=len(m);p=D['pa' if w=='A' else 'pb'];y=(D['f']-D['tr']-(D['B'] if w=='A' else D['A']))*100;j=np.random.default_rng(0).choice(len(p),min(30000,len(p)),replace=False);a[k,0].plot(np.r_[p[j],p[j]+1],np.r_[y[j],y[j]],',',c='#bbb');a[k,0].plot((np.arange(2*n)+.5)/n,np.r_[m,m]*100,c='#2a78d6');lo,hi=np.percentile(y,[.1,99.9]);a[k,0].set_ylim(lo-.2*(hi-lo),hi+.2*(hi-lo));a[k,0].set_title(f'TIC {tic} pair {w}, P {PA if w=="A" else PB:.6f} d (percent)')
        T,o=O[w];a[k,1].errorbar([r[1] for r in T],o,[r[3] for r in T],fmt='o');a[k,1].set_title(f'pair {w}: seconds early (-) or late (+)')
    f.tight_layout();f.savefig(png,dpi=50)
