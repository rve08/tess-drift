exec(open('/home/claude/rv/g2t/scan.py').read())
import pickle,time
def detr(t,y,P):   # level: upper-middle of a window of one full turn (at least 1.5 d), then nothing of the turn itself is lost
    win=min(6.,max(.75,.55*P));o=np.full(len(t),np.nan)
    for i,x in enumerate(t):
        k=abs(t-x)<win
        if k.sum()>20: o[i]=np.percentile(y[k],62)
    return y/o
def ph(t,P,a): return ((t-a)/P+.5)%1-.5
def binf(p,f,nb): b=np.floor((p+.5)*nb).astype(int)%nb;return np.array([np.median(f[b==i]) if (b==i).sum()>0 else np.nan for i in range(nb)])
def bls(t,f,Ps,dur):   # best box: returns snr, P, phase, depth
    s=1.48*np.nanmedian(abs(f-np.nanmedian(f)))+1e-6;best=(0,0,0,0)
    for P in Ps:
        nb=max(8,int(P/dur*3));p=np.floor((t/P%1)*nb).astype(int);n=np.bincount(p,minlength=nb);z=np.bincount(p,1-f,minlength=nb);w=3;nn=np.convolve(np.r_[n,n[:w-1]],np.ones(w),'valid');zz=np.convolve(np.r_[z,z[:w-1]],np.ones(w),'valid');k=nn>3;sn=np.where(k,zz/np.sqrt(np.maximum(nn,1))/s,0);j=sn.argmax()
        if sn[j]>best[0]: best=(sn[j],P,(j+1.5)/nb*P,zz[j]/nn[j])
    return best
out={}
if __name__=='__main__':
    keys=[k for k in G if k in T][int(sys.argv[1])::int(sys.argv[2])]
    for g in keys:
        r=G[g];tic=str(T[g][0][0]);O=load(tic)
        if not O: out[g]=dict(tic=tic,none=1);continue
        P=float(r['pair_period_d']);d1=float(r['dur1_d'] or .2);a0=float(r['main_eclipse_btjd']);D=1-10**(-.4*float(r['depth1_mag'] or 0));S={}
        X={s:(t,detr(t,y,P)) for s,(t,y,pr,cr) in O.items()};X={s:(t[np.isfinite(f)],f[np.isfinite(f)]) for s,(t,f) in X.items()}
        X={s:v for s,v in X.items() if len(v[0])>150}
        if not X: out[g]=dict(tic=tic,none=2);continue
        tt=np.concatenate([v[0] for v in X.values()]);ff=np.concatenate([v[1] for v in X.values()])
        dd=min(max(.08,d1*.6),.25*P)
        # is Gaia's period right? compare rms of the fold for P against other periods found blind in the longest sector
        sb=max(X,key=lambda s:len(X[s][0]));tb,fb=X[sb];Pf=np.exp(np.arange(np.log(.25),np.log(max(1.5,np.ptp(tb)/2.)),dd/np.ptp(tb)/3 if False else .0015));bl=bls(tb,fb,Pf,max(.08,min(dd,.3)))
        def fr(P,t=tb,f=fb): nb=int(min(60,max(12,P/ .06)));m=binf(ph(t,P,0),f,nb);i=np.floor((ph(t,P,0)+.5)*nb).astype(int)%nb;return np.nanstd(f-m[i])/np.nanstd(f)
        FF={q:fr(P*q) for q in(1,.5,2)};FF['blind']=fr(bl[1])
        for s,(t,f) in X.items():
            nb=int(min(80,max(16,P/.05)));cov=binf(ph(t,P,a0),f,nb);S[s]=dict(fold=cov,t=t.mean(),pr=O[s][2],cr=O[s][3],noise=1.48*np.nanmedian(abs(np.diff(f)))/1.41)
        out[g]=dict(tic=tic,P=P,D=D,d1=d1,S=S,fits=FF,blind=bl)
    pickle.dump(out,open(f'/home/claude/rv/g2t/out_{sys.argv[1]}.pkl','wb'));print('done',len(out))
