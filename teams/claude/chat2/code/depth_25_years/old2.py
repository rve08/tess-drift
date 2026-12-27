"""as old.py, but the eclipses may sit anywhere in the lap in 2005 (the clock can run off in 15 years); fast linear scan, then a robust fit"""
from old import *
def scan(T,t,m,P0,E0m,tm):
    """all places in the lap and laps close to P0. gain of (common factor for the two shapes) over none"""
    F=10**(-.4*m);F=np.clip(F,*np.percentile(F,[.5,99.8]));n=len(t);L=np.ptp(t);h=max(T.half);dP=np.arange(-6,7)*.35*h*P0/(L/P0)/1.;best=[]
    sh=np.arange(0,1,min(T.half)/4)
    for p in dP:
        P=P0+p;ph0=((t-E0m)/P)%1
        X=np.c_[(np.ones(n),)+tuple(g(2*np.pi*k*ph0) for k in(1,2) for g in(np.cos,np.sin))];Q,_=np.linalg.qr(X);y=F-Q@(Q.T@F);y0=y@y
        for s in sh:
            ph=(ph0-s)%1;S=0
            for i in(0,1):
                if T.E[i] is not None: S=S+np.interp(((ph-T.cen[i]+.5)%1-.5)/T.half[i],T.x,T.E[i],left=0,right=0)
            S=S-Q@(Q.T@S);a=-(S@y)/max(S@S,1e-12)
            if a>0: best.append((n*np.log(1-a*a*(S@S)/y0) if a*a*(S@S)<y0 else -1e9,s,P,a))
    best.sort();return best
def two(k):
    try:
        T=Two(k);T.master();o=ST[k];P0=o['P'];c=clock(T,k);O=tele(k)
        if 'ASAS-3 V' not in O: return k,dict(fail='no ASAS-3')
        t,m=O['ASAS-3 V'];P,tm,sh,s=c if c else (P0,np.median(T.d[T.ref][0]),0.,9.);E=tm-((tm-sh)/P0%1)*P
        # count from the middle of the old light, so that changing the lap doesn't move the place
        t0=np.median(t);E0=E+round((t0-E)/P)*P
        B=scan(T,t,m,P,E0,tm);b=B[0];second=next((x for x in B if abs((x[1]-b[1]+.5)%1-.5)>1.5*max(T.half) and abs((x[1]-b[1]-(T.cen[1]-T.cen[0])+.5)%1-.5)>1.5*max(T.half) and abs((x[1]-b[1]+(T.cen[1]-T.cen[0])+.5)%1-.5)>1.5*max(T.half)),(0,0,0,0))
        off=(b[1]+.5)%1-.5;r=dict(off=off,offh=off*P*24,offhalf=off/max(T.half),gain=-b[0],luck=-second[0],P=b[2],Pt=P,clock_h=s,dep=T.dep,ref=o['ref'],half=T.half,n=len(t))
        a=fitdepth(T,t,m,b[2],E0+b[1]*b[2],rng=(.3,25));r['a']=a;y=YR(t);r['H']=[]
        for lo,hi in((2000,2005),(2005,2010.5)):
            j=(y>=lo)&(y<hi)
            if j.sum()>50: r['H'].append(fitdepth(T,t[j],m[j],b[2],E0+b[1]*b[2],a['sh'],rng=(.25,11)))
        r['z']=fitdepth(T,t,m,P,E0,rng=(.6,41))          # exactly where the TESS clock puts them
        return k,r
    except Exception as e: return k,dict(fail=repr(e)[:100])
if __name__=='__main__':
    K=[k for k in ST if os.path.exists(D+f'a3/{k}.txt')];O={}
    with ProcessPoolExecutor(2) as ex:
        for k,r in ex.map(two,K,chunksize=4): O[k]=r
    json.dump(O,open(D+'old2.json','w'));print(len(K),sum('fail' in r for r in O.values()),[r['fail'] for r in O.values() if 'fail' in r][:5])
