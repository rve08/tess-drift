# claude4: my own eclipse timing for TIC 396486931. One shift per sector and eclipse type; every single eclipse gets its own quadratic baseline and depth.
# Template = running median of all eclipses, aligned by the shifts, iterated. Errors: bootstrap over the single eclipses of a sector (200 draws).
import numpy as np,sys,os,json,csv
from astropy.io import fits
P,T0={'p':1.0237597902,'s':1.0237597902},{'p':2882.5481815,'s':2883.0611619}
HW=1.10/24; W=2.3*HW                       # half eclipse length and window, days
def lc(tic,kind,s,flux):
    f=f'lc/{tic}_{kind}_{s}.fits'
    if not os.path.exists(f): return None
    d=fits.open(f)[1].data; q=(d['QUALITY']&(4095 if kind=='qlp' else 65535))==0; t=d['TIME'][q].astype(float)
    col={'SAP':'SAP_FLUX','PDC':'PDCSAP_FLUX','KSP':'KSPSAP_FLUX','DET':'DET_FLUX'}[flux]
    if col not in d.names: return None
    y=d[col][q].astype(float); ok=np.isfinite(t+y)&(y>0); return t[ok],y[ok]/np.median(y[ok])
def cut(t,y,ty,shift):
    """list of (cycle, x, y) windows around each predicted eclipse"""
    out=[]; n0=int(np.floor((t[0]-T0[ty])/P[ty])); n1=int(np.ceil((t[-1]-T0[ty])/P[ty])); dt=np.median(np.diff(t))
    for n in range(n0,n1+1):
        m=T0[ty]+n*P[ty]+shift; i=np.searchsorted(t,[m-W,m+W]); x=t[i[0]:i[1]]-m
        if len(x)<.85*2*W/dt or (np.abs(x)<HW).sum()<.85*2*HW/dt or (x<-HW).sum()<.6*(W-HW)/dt or (x>HW).sum()<.6*(W-HW)/dt: continue
        out.append((n,x,y[i[0]:i[1]]))
    return out
G=np.linspace(-1.25*W,1.25*W,201)
def norm(x,y):
    o=np.abs(x)>HW; c=np.polyfit(x[o],y[o],2 if False else 1); return y/np.polyval(c,x)
def template(S,ty):
    X=[];Y=[]
    for w in S:
        for n,x,y in w: X.append(x);Y.append(norm(x,y))
    X=np.concatenate(X);Y=np.concatenate(Y); e=np.linspace(-W,W,86); i=np.digitize(X,e)-1; c=(e[1:]+e[:-1])/2; m=np.array([np.median(Y[i==k]) for k in range(len(c))])
    k=np.array([.25,.5,.25]); m2=np.r_[m[0],np.convolve(m,k,'valid'),m[-1]]; return lambda x:np.interp(x,c,1-m2)
def fit(wins,tp,lim=900,order=2):
    """chi2 as a function of a common shift; returns best shift (s) and per-eclipse chi2 curves for the bootstrap"""
    d=np.arange(-lim,lim+1,15.)/86400; C=np.zeros((len(wins),len(d)))
    for j,(n,x,y) in enumerate(wins):
        for k,dd in enumerate(d):
            M=np.c_[tuple(x**p/W**p for p in range(order+1))+(-tp(x-dd),)]; b,*_=np.linalg.lstsq(M,y,rcond=None); r=y-M@b; C[j,k]=r@r
        s2=C[j].min()/(len(x)-order-2); C[j]/=s2
    return d,C
def peak(d,c):
    k=int(np.clip(np.argmin(c),2,len(d)-3)); p=np.polyfit(d[k-2:k+3]-d[k],c[k-2:k+3],2); return (d[k]-p[1]/(2*p[0]))*86400 if p[0]>0 else d[k]*86400
def run(tic='396486931',secs=(18,19,25,26,52,53,58,59,73),kind='spoc',flux='PDC',order=2,start=None,tpl=None,nboot=200,verbose=True):
    res={}; T={}
    for ty in 'ps':
        L={s:lc(tic,kind,s,flux) for s in secs}; L={s:v for s,v in L.items() if v is not None}; sh={s:(start or {}).get((ty,s),0.)for s in L}
        for it in range(4 if tpl is None else 2):
            S={s:cut(*L[s],ty,sh[s]/86400) for s in L}; S={s:w for s,w in S.items() if len(w)>=5}
            tp=template([S[s] for s in S],ty) if tpl is None else tpl[ty]
            for s in S: d,C=fit(S[s],tp,900 if it<2 else 400,order); g=peak(d,C.sum(0)); sh[s]+=g
        rng=np.random.default_rng(5)
        for s in S:
            S[s]=cut(*L[s],ty,sh[s]/86400); d,C=fit(S[s],tp,600,order); g=peak(d,C.sum(0)); b=[peak(d,C[rng.integers(0,len(C),len(C))].sum(0)) for _ in range(nboot)]
            n=np.array([w[0] for w in S[s]]); dep=[]
            for (nn,x,y) in S[s]:
                M=np.c_[tuple(x**p/W**p for p in range(order+1))+(-tp(x-g/86400),)]; bb,*_=np.linalg.lstsq(M,y,rcond=None); dep.append(bb[-1])
            res[(ty,s)]=(T0[ty]+n.mean()*P[ty]+(sh[s]+g)/86400,sh[s]+g,np.std(b),len(n),np.median(dep))
            if verbose: print(ty,s,'t %.3f  O-C %8.1f +- %5.1f s  n=%d depth ratio %.3f'%res[(ty,s)][:1]+'' if False else '%s %3d t %.3f  O-C %8.1f +- %5.1f s  n=%2d  depth ratio %.3f'%(ty,s,*res[(ty,s)]),flush=True)
        T[ty]=tp
    return res,T
if __name__=='__main__':
    ref={(r['type'],int(r['sector'])):(float(r['oc_seconds']),float(r['err_seconds'])) for r in csv.DictReader(open('/mnt/user-data/uploads/tess-drift/teams/claude/times_extended.csv')) if r['tic']=='396486931'}
    st={k:v[0] for k,v in ref.items()}
    A,T=run(start=st); B,_=run(flux='SAP',start=st,verbose=False); D,_=run(order=1,start=st,verbose=False)
    print('type sector | mine PDC quad | SAP | linear baseline | claude1')
    for k in sorted(A): print(k,'%.1f +- %.1f | %.1f | %.1f | %.1f +- %.1f'%(A[k][1],A[k][2],B.get(k,(0,np.nan))[1],D.get(k,(0,np.nan))[1],*ref.get(k,(np.nan,np.nan))))
    x=np.linspace(-W,W,400); np.savez('templates.npz',x=x,p=T['p'](x),s=T['s'](x))
    json.dump({f'{a}{b}':[float(z) for z in v] for (a,b),v in A.items()},open('times_mine.json','w'))
