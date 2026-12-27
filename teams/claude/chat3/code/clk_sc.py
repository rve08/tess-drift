"""claude3: second clock. eclipse delays (mytime) + pulsations in what is left. Follows RULE_second_clock_wide.md"""
import sys,os,json,glob,pickle,warnings,numpy as np,time;warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/claude/work/wob');W='/home/claude/work/wob';os.chdir(W)
import mytime as M,dl
from scipy.ndimage import median_filter
from multiprocessing import Pool
from concurrent.futures import ThreadPoolExecutor
OUT='/home/claude/work/sc/res/';os.makedirs(OUT,exist_ok=True)
def epoch(L,P):
    t=np.concatenate([a[1] for a in L]);y=np.concatenate([a[2] for a in L]);n=600;b=(((t/P)%1)*n).astype(int).clip(0,n-1);m=np.array([np.median(y[b==i]) if (b==i).sum()>4 else np.nan for i in range(n)]);m=np.where(np.isfinite(m),m,np.nanmedian(m));m=np.convolve(np.r_[m[-2:],m,m[:2]],np.ones(5)/5,'valid');return (int(np.argmin(m))+.5)/n*P+np.floor(t.min()/P)*P
def bestP(L,P):      # refine the period on the folded main dip, sector by sector phase
    return P
def left(L,P,T0,oc):
    """remove the pair per sector (aligned by its own delay), return list (sector,t,resid,weight)"""
    nb=int(np.clip(P*360,60,500));c=(np.arange(nb)+.5)/nb;F=[(s,t,y,((t-T0-oc.get(s,0)/86400)/P)%1) for s,t,y,*_ in L]
    def fold(ph,y):
        i=np.minimum((ph*nb).astype(int),nb-1);o=np.argsort(i,kind='stable');i,y=i[o],y[o];e=np.searchsorted(i,np.arange(nb+1));m=np.array([np.median(y[a:b]) if b-a>3 else np.nan for a,b in zip(e[:-1],e[1:])]);g=np.isfinite(m);return (np.r_[c[g]-1,c[g],c[g]+1],np.r_[m[g],m[g],m[g]]) if g.sum()>.5*nb else None
    al=None;out=[]
    for s,t,y,ph in F:
        m=fold(ph,y) if np.ptp(t)/P>=5 else None
        if m is None:
            if al is None:al=fold(np.concatenate([f[3] for f in F]),np.concatenate([f[2] for f in F])) or 0
            if al==0:continue
            m=al
        r=y-np.interp(ph,*m);i=np.minimum((ph*nb).astype(int),nb-1);sc=np.array([1.48*np.median(abs(r[i==k]-np.median(r[i==k]))) if (i==k).sum()>5 else np.nan for k in range(nb)]);g0=np.nanmedian(sc);w=np.where(np.isfinite(sc)&(sc<1.6*g0),1.,0.)[i]
        k=np.floor((t-t[0])*8).astype(int);n=k.max()+1;cn=np.bincount(k,w,n);b=np.bincount(k,w*r,n)/np.maximum(cn,1e-9);g=np.where(cn>10)[0]
        if len(g)>5:r=r-np.interp((t-t[0])*8-.5,g,b[g])
        w=w*(abs(r)<5*g0)
        if w.sum()>4000:out.append((int(s),t,r,w))
    return out
NF=2**16
def spec(R,Y):
    F=0
    for (s,t,_,w),y in zip(R,Y):
        i=np.round((t-t[0])*720).astype(int);k=i<NF;a=np.zeros(NF);a[i[k]]=(y*w)[k];F=F+abs(np.fft.rfft(a,2*NF))**2*4/w.sum()**2
    return np.fft.rfftfreq(2*NF,1/720),np.sqrt(F/len(R))
def amp(t,y,w,f):
    X=np.ones((len(t),1+2*len(f)));tm=t.mean();a=2*np.pi*np.outer(t-tm,f);X[:,1::2]=np.cos(a);X[:,2::2]=np.sin(a);g=w>0;c,*_=np.linalg.lstsq(X[g],y[g],rcond=None);r=y-X@c;return c[1::2]-1j*c[2::2],np.std(r[g])*np.sqrt(2/g.sum()),r,tm
def modes(R,P,nmax=8):
    F=[];Y=[r[2] for r in R];fo=1/P
    for _ in range(nmax):
        f,A=spec(R,Y);N=median_filter(A,int(3/f[1])|1);sn=A/N;d=abs(f/fo-np.round(f/fo))*fo;g=(f>5)&(f<300)&(d>.05)
        for x in F:g&=abs(f-x)>.03
        i=int(np.argmax(np.where(g,sn,0)))
        if sn[i]<3.0:break
        F.append(float(f[i]));Y=[amp(t,y,w,F)[2] for s,t,y,w in R]
    return F
def star(a):
    tic,P,ptp,src=a;fn=OUT+tic+'.pkl'
    if os.path.exists(fn):return tic
    keep=os.path.exists(f'lc/{tic}/DONE')
    try:
        os.makedirs(f'lc/{tic}',exist_ok=True);R=dl.q(tic)
        if len(R)>22:R=sorted(R,key=lambda r:r['sequence_number']);R=[R[i] for i in np.unique(np.linspace(0,len(R)-1,22).round().astype(int))]
        with ThreadPoolExecutor(2) as ex:list(ex.map(dl.get,[(tic,r) for r in R]))
        L=M.read(tic);d=dict(tic=tic,src=src,n=len(L),P=P)
        if len(L)<6:d['fail']='few sectors';pickle.dump(d,open(fn,'wb'));return tic
        T0=M.cat[tic]['t0_btjd'] if tic in M.cat else epoch(L,P);T0=float(T0);o=M.run(tic,'PDCSAP_FLUX',1,P,T0);oc={}
        for n in 'ps':
            if n in o:d[n]=o[n]
        if 'p' not in o:d['fail']='no eclipse times';pickle.dump(d,open(fn,'wb'));return tic
        S=o['p'];x=S[:,1];c=np.polyfit(x,S[:,2],1);d['ptp']=float(np.ptp(S[:,2]-np.polyval(c,x)));oc={int(r[0]):float(r[2]) for r in S}
        R=left(L,P,T0,oc);F=modes(R,P);d['F']=F
        if F:
            Z,E,T,K=[],[],[],[]
            for s,t,y,w in R:z,e,_,tm=amp(t,y,w,F);Z.append(z);E.append(e);T.append(tm);K.append(s)
            d.update(Z=np.array(Z),E=np.array(E),T=np.array(T),S=np.array(K),oc=oc,er={int(r[0]):float(r[3]) for r in S});sn=abs(d['Z'])/d['E'][:,None]
            if ((sn>6).sum(0)>=6).any():pickle.dump(R,open(OUT+tic+'.res','wb'))
        pickle.dump(d,open(fn,'wb'))
    except Exception as e:pickle.dump(dict(tic=tic,fail=repr(e)[:120]),open(fn,'wb'))
    if not keep:
        for f in glob.glob(f'lc/{tic}/*'):os.remove(f)
        try:os.rmdir(f'lc/{tic}')
        except OSError:pass
    return tic
if __name__=='__main__':
    if len(sys.argv)>1:J=[(a.split(':')[0],float(a.split(':')[1]),0,'x') for a in sys.argv[1:]]
    else:J=[(t,v[1],v[0],v[2]) for t,v in json.load(open('/home/claude/work/sc/list.json')).items()]
    t0=time.time()
    with Pool(2) as p:
        for i,t in enumerate(p.imap_unordered(star,J)):
            if i%10==9 or len(J)<9:print(i+1,'of',len(J),t,'min %.1f'%((time.time()-t0)/60),flush=True)
    print('DONE')
