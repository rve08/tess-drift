# Repeating extra dips in the light left over after removing the pair: second eclipsing pairs or planets.
# RULE written before running: box search 0.3-30 d on 10-min bins, weights from the scatter at each phase, 1.5-day running median removed.
#  score = depth / its error, with the error scaled by the scatter of the same statistic (red noise). LEAD: score>9, seen in >=3 separate dips,
#  not a multiple of the pair's own period (within 0.2%), upside-down search of the same star gives a clearly lower score (ratio>1.5).
import sys,json,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import dips as d,shared as sh
from multiprocessing import Pool
from scipy.ndimage import median_filter
def clean(tic,inject=None):
    T,Y,WW=[],[],[]
    for q,tb,y,sw in d.residual(tic,inject=inject):
        ok=np.isfinite(y);z=np.where(ok,y,np.interp(tb,tb[ok],y[ok]));n=int(1.5/d.B)|1;z=z-median_filter(z,n,mode='nearest');z=z[ok];t=tb[ok];w=sw[ok]
        s=1.48*np.median(np.abs(z));k=(z<4*s);T.append(t[k]);Y.append(z[k]);WW.append(w[k]/np.median(w[k])/s**2)
    return np.concatenate(T),np.concatenate(Y),np.concatenate(WW)
import ctypes
_L=ctypes.CDLL('claude/libbls.so');_d=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');_L.bls.argtypes=[ctypes.c_int,_d,_d,_d,ctypes.c_int,_d,ctypes.c_int,_d,_d];_L.bls.restype=None
def bls(t,y,w,P,dur=(.08,.16,.3)):
    c=lambda x:np.ascontiguousarray(x,dtype=np.float64);o=np.zeros((len(P),4));D=c(dur);_L.bls(len(t),c(t),c(y),c(w),len(P),c(P),len(D),D,o);return o
def periods(span,lo=.3,hi=30):
    P=[lo]
    while P[-1]<hi:P.append(P[-1]+max(P[-1]**2/span*.05/ P[-1]*1.0,1e-6))
    return np.array(P)
def one(a):
    tic,inj=a
    try:
        t,y,w=clean(tic,inj);Pin=sh.clock(tic)[1]['p'][1];span=np.ptp(t)
        # coarse search inside blocks of data, summing the score over blocks, so that small period errors don't matter
        g=np.r_[0,np.flatnonzero(np.diff(t)>60)+1,len(t)];blocks=[(g[i],g[i+1]) for i in range(len(g)-1) if g[i+1]-g[i]>1500];r={}
        bl=max(np.ptp(t[a:b]) for a,b in blocks);f=np.arange(1/min(25,bl/2.5),1/.35,.03/ bl*1.5);P=1/f
        def half(a_,b_):                       # 30-min bins for the coarse search only
            k=np.floor((t[a_:b_]-t[a_])*48).astype(int);n=k.max()+1;W_=np.bincount(k,w[a_:b_],n);g_=W_>0;return (np.bincount(k,w[a_:b_]*t[a_:b_],n)/np.maximum(W_,1e-300))[g_],(np.bincount(k,w[a_:b_]*y[a_:b_],n)/np.maximum(W_,1e-300))[g_],W_[g_]
        HB=[half(*b_) for b_ in blocks]
        for sg in(1,-1):
            tot=np.zeros(len(P));bb=None
            for th,yh,wh in HB:
                o=bls(th,sg*yh,wh,P);m=np.median(o[:,0]);s=1.48*np.median(np.abs(o[:,0]-m))+1e-9;tot+=np.clip((o[:,0]-m)/s,0,None)**2
            bad=np.zeros(len(P),bool)
            for k in range(1,9):
                for j in range(1,5):bad|=np.abs(P/(Pin*k/j)-1)<max(.002,.3*Pin*k/j/bl)
            tot=np.sqrt(tot/len(blocks));tot[bad]=0;r[sg]=(tot,P)
        c=[]
        tot,P_=r[1]
        for _ in range(3):
            i=int(np.argmax(tot));c.append((P_[i],float(tot[i])));tot=np.where(np.abs(P_/P_[i]-1)<.02,0,tot)
        # refine the best ones on the full data
        res=[]
        for p,s in c:
            fp=np.linspace(p*(1-.6*p/bl*.12),p*(1+.6*p/bl*.12),1);w0=.12*p/bl*p*.6;PP=np.arange(p-w0*3,p+w0*3,.02*p/span*1.2)
            if len(PP)>6000:PP=PP[np.linspace(0,len(PP)-1,6000).astype(int)]
            o=bls(t,y,w,PP);u=bls(t,-y,w,PP);i=int(np.argmax(o[:,0]));pb=PP[i];ph=((t-o[i,1]+pb/2)%pb)-pb/2;q=np.abs(ph)<o[i,2]/2;E=np.unique(np.round((t[q]-o[i,1])/pb));
            # dip-by-dip depths for an honest error
            de=[]
            for e in E:
                x=q&(np.round((t-o[i,1])/pb)==e);l=(np.abs(t-(o[i,1]+e*pb))<1.0)&(np.abs(ph)>o[i,2]*.75)
                if x.sum()>=4 and l.sum()>=20:de.append(np.median(y[l])-np.average(y[x],weights=w[x]))
            de=np.array(de);sc=float(np.mean(de)/(de.std(ddof=1)/np.sqrt(len(de)))) if len(de)>2 and de.std()>0 else 0.
            res.append(dict(P=float(pb),t0=float(o[i,1]),dur=float(o[i,2]),depth=float(np.mean(de)) if len(de) else 0.,score=sc,ndips=len(de),coarse=s,sde=float(o[i,0]),up=float(u[:,0].max()),frac=float((de>0).mean()) if len(de) else 0.))
        return dict(tic=tic,Pin=Pin,nb=len(blocks),flip=float(r[-1][0].max()),res=res)
    except Exception as x:return dict(tic=tic,err=repr(x)[:100])
if __name__=='__main__':
    T=sorted([str(k) for k,(st,r) in sh.R.items() if r],key=int) if sys.argv[1]=='all' else sys.argv[1:]
    with Pool(2) as p:R=p.map(one,[(t,None) for t in T],chunksize=1)
    if sys.argv[1]=='all':json.dump(R,open('data/second.json','w'))
    else:
        for r in R:print(json.dumps(r,default=lambda v:round(float(v),4))[:900])
