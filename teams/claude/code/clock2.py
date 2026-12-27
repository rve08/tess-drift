# Clock test (rule 3-5 in puls.py): do the pulses arrive early and late together with the eclipses?
import sys,json,csv,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import puls,shared as sh
def ecl(tic):
    r,ck=sh.clock(tic);P=ck['p'][1];oc,er=ck['p'][2],ck['p'][3];o2=ck['s'][2] if 's' in ck else {};S=sorted(oc);return {q:(oc[q] if q not in o2 or not np.isfinite(o2[q]) else oc[q],er[q]) for q in S}
def amp(t,y,w,F,t0):
    X=np.ones((len(t),1+2*len(F)));
    for k,f in enumerate(F):a=2*np.pi*f*(t-t0);X[:,1+2*k]=np.cos(a);X[:,2+2*k]=np.sin(a)
    g=w>0;c,*_=np.linalg.lstsq(X[g],y[g],rcond=None);r=y[g]-X[g]@c;s=np.std(r);z=c[1::2]-1j*c[2::2];return z,s*np.sqrt(2/g.sum()),r
def prewhiten(R,Porb,nmax=14,fmin=4.,snr=5.):
    """list of frequencies, found one after another in the sum of all sectors' power, each removed per sector"""
    R=[list(x) for x in R];F=[];from scipy.ndimage import median_filter
    Y=[x[2].copy() for x in R]
    for _ in range(nmax):
        f,A,K=puls.spec([(x[0],x[1],y,x[3],x[4]) for x,y in zip(R,Y)]);N=median_filter(A,int(3/f[1])|1);sn=A/N;fo=1/Porb;d=np.abs(f/fo-np.round(f/fo))*fo;g=(f>fmin)&(f<300)&(d>.05);i=int(np.argmax(np.where(g,sn,0)))
        if sn[i]<max(2.2,snr*np.sqrt(1/ max(K,1))*1.5):break
        F.append(float(f[i]))
        for j,x in enumerate(R):z,e,_=amp(x[1],x[2],x[3],F,x[1][0]);X=sum((np.real(z[k]*np.exp(2j*np.pi*F[k]*(x[1]-x[1][0]))) for k in range(len(F))));Y[j]=x[2]-X
    return F
def track(tic,F=None,nmax=12):
    R,Porb=puls.left(tic);F=F or prewhiten(R,Porb,nmax);t0=np.mean([x[1].mean() for x in R]);out=[]
    # sharpen each frequency coherently, allowing for the slow delays: maximise the sum over neighbouring sectors of |z| after fitting, simple version: step through f and keep the best smoothness of phase
    Z=[];E=[];T=[];S=[]
    for q,t,y,w,g0 in R:z,e,_=amp(t,y,w,F,t.mean());Z.append(z);E.append(e);T.append(t.mean());S.append(q)
    return dict(F=np.array(F),Z=np.array(Z),E=np.array(E),T=np.array(T),S=np.array(S),P=Porb,t0=t0)
def delays(D,k,D_ecl=None):
    """arrival delays (s) of mode k per sector, cycle counting by trying fine frequency steps; if D_ecl given, use it (times kk) to guide nothing: kept independent"""
    f=D['F'][k];ph=np.angle(D['Z'][:,k]);T=D['T'];s=D['E']/np.abs(D['Z'][:,k]);return ph,s,T,f
def fitk(D,k,oc,ks=(1.,-1.,0.),free=True):
    """phase model: ph = c + 2 pi (T-t0)(df) - 2 pi f*K*oc/86400 ; phases are measured relative to exp(2 pi i f (t - tmean)), so add f*tmean"""
    ph,s,T,f=delays(D,k);g=np.array([q in oc for q in D['S']]);o=np.array([oc[q][0] if q in oc else 0. for q in D['S']]);z=np.exp(1j*(ph-2*np.pi*((f*(T-D['t0']))%1)))[g];s=np.sqrt(s[g]**2+.05**2);w=1/s**2;x=(T-D['t0'])[g];o=o[g];span=np.ptp(x);st=.08/span;df=np.arange(-.02,.02,st)
    E=np.exp(-2j*np.pi*np.outer(df,x));K=np.arange(-6,6.001,.05);res=np.empty((len(K)))
    best=[]
    for i,kk in enumerate(K):
        c=np.abs((E*(z*np.exp(2j*np.pi*f*kk*o/86400)*w)[None]).sum(1))/w.sum();j=int(np.argmax(c));res[i]=c[j];best.append(df[j])
    return K,res,np.array(best),g.sum(),w
if __name__=='__main__':
    F={r['tic']:r for r in csv.DictReader(open('/mnt/user-data/outputs/tess-drift/teams/claude/shared/flagged.csv'))};T=sys.argv[1:] or list(F)
    for tic in T:
        try:
            D=track(tic);oc=ecl(tic)
        except Exception as e:print(tic,'error',repr(e)[:90]);continue
        A=np.abs(D['Z']);sn=A/D['E'][:,None];print('=====',tic,'P %.4f'%D['P'],'sectors',len(D['S']),'eclipse delays %.0f to %.0f s'%(min(v[0] for v in oc.values()),max(v[0] for v in oc.values())))
        for k in np.argsort(-np.median(sn,0)):
            n=(sn[:,k]>6).sum()
            if n<7:continue
            K,c,df,m,w=fitk(D,k,oc);i=int(np.argmax(c));i0=int(np.argmin(abs(K)));i1=int(np.argmin(abs(K-1)));print('  f %.4f/d amp %.3f ppt, median S/N %.0f, %d sectors | coherence: k=0 %.3f, k=+1 %.3f, best %.3f at k=%.2f'%(D['F'][k],1e3*np.median(A[:,k]),np.median(sn[:,k]),n,c[i0],c[i1],c[i],K[i]))
        np.savez(f'data/clock_{tic}.npz',**D)
