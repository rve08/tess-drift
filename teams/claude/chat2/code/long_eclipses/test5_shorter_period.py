# test 5a: does lap / n fit?

import sys,glob;sys.argv=['x','0','all.json'];exec(open('/home/claude/rv/le/hits.py').read().split("if __name__=='__main__'")[0])
from astropy.io import fits
R=list(csv.DictReader(open(W+'le/long_eclipses.csv')));bad=[];LO={**load('all'),**load('big')}
def tess(g):
    o=[]
    for f in glob.glob(W+f'le/lc/{g}/*.fits'):
        d=fits.open(f)[1].data;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);q=np.array(d['QUALITY'])&~4096;k=np.isfinite(t+y)&(q==0);t,y=t[k],y[k]
        if len(t)<100: continue
        b=np.floor(t*8).astype(int);u,i=np.unique(b,return_inverse=True);x=np.array([t[i==j].mean() for j in range(len(u))]);z=np.array([np.median(y[i==j]) for j in range(len(u))]);m=np.array([np.median(z[abs(x-c)<1.6]) for c in x]);z=z/m;s=max(1.48*np.median(abs(z-1)),.003);o.append(np.c_[x,z,np.full(len(x),s)])
    return np.concatenate(o) if o else np.zeros((0,3))
out=[]
for r in R:
    g=r['gaia_dr4'];B=LO[g]['best'];P,T,h,D=B[1],B[2],B[3],B[6];A=asas(g);X=gaia(g);TS=tess(g);O=np.r_[A,X,TS];O=O[np.argsort(O[:,0])]
    lim=max(1.,8*h);res=[]
    for n in range(2,int(P/lim)+1):
        p=P/n;H=min(h,.06*p);ph=(O[:,0]-T)/p;k=np.round(ph);x=(ph-k)*p;i=np.where(abs(x)<H)[0]
        # only the NEW dates: those that are not dates of the full lap
        ex=np.round((O[i,0]-T)/P);new=abs(O[i,0]-T-ex*P)>H*1.5;i=i[new]
        if len(i)<3: continue
        a=(k[i]-k[i].min()).astype(int);w=1/O[i,2]**2;sw=np.bincount(a,w);sd=np.bincount(a,w*(1-O[i,1]));j=sw>0;z=sd[j]/np.sqrt(sw[j]);dep=sd[j]/sw[j];N=j.sum();sure=1/np.sqrt(sw[j])<D/4   # dates where a dip this deep would show at 4 sigma
        if sure.sum()<2: continue
        res.append((np.mean(dep[sure]>.4*D),n,p,sure.sum(),np.median(dep[sure])/D))
    res.sort(reverse=True);b=res[0] if res else (0,)
    out.append((b[0],g,r['tic'],round(P,2),int(B[5]),b[1:],len(res)))
out.sort(key=lambda x:-x[0])
for x in out[:25]: print('share of extra dates with a dip %.2f'%x[0],x[1:])
print('median of the best share',np.median([x[0] for x in out]),'above .6:',sum(x[0]>.6 for x in out))
json.dump([(x[1],float(x[0]),[float(q) for q in x[5]]) for x in out],open(W+'le/sub.json','w'))


# test 5b: deep nights that the lap does not explain (run on its own)

import sys;sys.argv=['x','0','all.json'];exec(open('/home/claude/rv/le/hits.py').read().split("if __name__=='__main__'")[0])
R=list(csv.DictReader(open(W+'le/long_eclipses.csv')));LO={**load('all'),**load('big')};out=[]
for r in R:
    g=r['gaia_dr4'];B=LO[g]['best'];P,T,D=B[1],B[2],B[6];A=asas(g);d=1-A[:,1];k=np.where((d>.6*D)&(d>.04)&(d/A[:,2]>4.5))[0];x=((A[k,0]-T)/P+.5)%1-.5;w=max(1.2/P,.012) if g!='5404908173836312448' else .04;a=abs(x)<w
    # second eclipse: any other phase where at least 3 of the left nights pile up within the same width
    y=x[~a];sec=np.nan
    if len(y)>=2:
        n=np.array([np.sum(abs((y-q+.5)%1-.5)<w) for q in y]);j=n.argmax()
        if n[j]>=2: sec=y[j]%1;a2=abs((y-y[j]+.5)%1-.5)<w;rest=(~a2).sum()
        else: rest=len(y)
    else: rest=len(y)
    out.append((int(rest),g,r['tic'],round(P,1),'main',int(a.sum()),'second at',round(float(sec),3),int(len(y)-rest),'nights',len(A)))
out.sort(reverse=True)
for x in out[:14]: print(x)
print('stars with 0, 1, 2, 3+ unexplained deep nights',[sum(o[0]==i for o in out) for i in(0,1,2)],sum(o[0]>2 for o in out))
