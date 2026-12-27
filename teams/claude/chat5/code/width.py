# Per sector: depth factor, width factor (stretch around mid-eclipse) and residual shift relative to the star's own average eclipse shape
import sys,os,glob,pickle,time,warnings;warnings.filterwarnings('ignore');sys.path[:0]=['code']
from common import *
from multiprocessing import Pool
def ph(t,T0,P):return (t-T0+P/2)%P-P/2
def smooth(y):
    k=np.array([-3,12,17,12,-3])/35.;return np.convolve(np.pad(y,2,mode='edge'),k,'valid')
def fitone(x,y,g,D,cl,mode='all'):
    """y = dip (1 - flux/baseline). Free: offset, slope, depth factor A, width factor w, shift d. cl: eclipse number, for errors from eclipse-to-eclipse scatter"""
    p=np.array([0.,0.,1.,0.,0.])            # offset, slope, A, ln w, shift
    dD=np.gradient(D,g)
    for it in range(12):
        w=np.exp(p[3]);u=(x-p[4])/w;m=np.interp(u,g,D);dm=np.interp(u,g,dD);J=np.c_[np.ones(len(x)),x,m,-p[2]*dm*u,-p[2]*dm/w];r=y-(p[0]+p[1]*x+p[2]*m)
        H=J.T@J;s=np.linalg.lstsq(H,J.T@r,rcond=None)[0];s[3]=np.clip(s[3],-.1,.1);p=p+s
        if np.abs(s[2:]).max()<1e-6:break
    w=np.exp(p[3]);u=(x-p[4])/w;m=np.interp(u,g,D);dm=np.interp(u,g,dD);J=np.c_[np.ones(len(x)),x,m,-p[2]*dm*u,-p[2]*dm/w];r=y-(p[0]+p[1]*x+p[2]*m);Hi=np.linalg.pinv(J.T@J);s2=r@r/max(len(x)-5,1);V=Hi*s2
    # cluster-robust errors (every eclipse is one cluster); keep the larger of the two
    B=np.zeros((5,5));C=np.unique(cl)
    for c in C:
        q=cl==c;v=J[q].T@r[q];B+=np.outer(v,v)
    n=len(C);Vc=Hi@B@Hi*(n/max(n-1,1));e=np.sqrt(np.maximum(np.diag(V),np.diag(Vc) if n>=3 else 0));return p,e,n,np.sqrt(s2)
def one(a):
    t,ck,(T,hw,cs)=a;O=[];hw=hw/24
    try:
        if not T or isinstance(T,str):return O
        for ty in 'ps':
            r=[z for z in T if z[1]==ty]
            if ty not in ck or not r:continue
            T0,P,oc,er=ck[ty];g=np.array([z[4] for z in r])/24;f=np.array([z[5] for z in r]);W=min(-g[0],g[-1]);D=smooth(1-f)
            for s in sorted(oc):
                fn=f'lc4/{t}_{s}.npz'
                if not os.path.exists(fn):continue
                z=np.load(fn);tt=z['t'];meta=z['meta'];x=ph(tt,T0+oc[s]/86400,P);q=np.abs(x)<W;o=np.abs(x)>1.25*hw;kk=np.round((tt-T0)/P).astype(int);res={}
                for nm in('f','sap'):
                    F=z[nm].astype(float);ok=np.isfinite(F);med=np.nanmedian(F[ok]) if ok.any() else np.nan;X=[];Y=[];K=[]
                    if not med>0:continue
                    F=F/med;B=z['bkg'].astype(float)
                    for c in np.unique(kk[q]):
                        i=q&(kk==c)&ok;j=i&o
                        if (x[j]<0).sum()<4 or (x[j]>0).sum()<4 or i.sum()<.75*2*W*720:continue
                        b=np.polyfit(x[j],F[j],1);X.append(x[i]);Y.append(1-F[i]/np.polyval(b,x[i]));K.append(np.full(i.sum(),c))
                    if not X:continue
                    X=np.concatenate(X);Y=np.concatenate(Y);K=np.concatenate(K);p,e,n,sg=fitone(X,Y,g,D,K);res[nm]=(p,e,n,sg,med)
                if 'f' not in res:continue
                p,e,n,sg,med=res['f'];ps=res.get('sap');fo=z['f'].astype(float)/med;xo=ph(tt,T0,P);out=np.abs(xo)>1.3*hw
                O.append(dict(tic=t,type=ty,sector=s,t=float(np.median(tt)),cam=int(meta[1]),ccd=int(meta[2]),crowd=float(meta[3]),flfr=float(meta[4]),n=n,depth0=float(D.max()),A=p[2],eA=e[2],lnw=p[3],ew=e[3],shift=p[4]*86400,eshift=e[4]*86400,noise=sg,flux=float(med),
                    A_sap=ps[0][2] if ps else np.nan,eA_sap=ps[1][2] if ps else np.nan,lnw_sap=ps[0][3] if ps else np.nan,ew_sap=ps[1][3] if ps else np.nan,sap=float(ps[4]) if ps else np.nan,bkg=float(np.nanmedian(z['bkg'])),x=float(np.nanmedian(z['x'])),y=float(np.nanmedian(z['y'])),oor=float(np.ptp(np.nanpercentile(fo[out],[5,95])))))
    except Exception as ex:print('ERR',t,repr(ex)[:120],flush=True)
    return O
if __name__=='__main__':
    C=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'data/clocks.pkl','rb'));J=[(t,o['ck'],o['x']) for t,o in C.items() if o['ck'] and o['x'] and o['x'][0]];t0=time.time();R=[]
    with Pool(2) as p:
        for r in p.imap_unordered(one,J,chunksize=2):R+=r
    R=pd.DataFrame(R).sort_values(['tic','type','sector']);R.to_csv('out/width.csv' if len(sys.argv)<2 else 'out/width_test.csv',index=False);print(len(R),R.tic.nunique(),round(time.time()-t0),'s')
