import sys;sys.path.insert(0,'code')
import tce_lc as L,numpy as np,pix
from gfold import rd
from tiltfit import blocked
t=93373156;st=L.ST[t]
# joint shapes: iterative folding of both periods, per-sector normalisation by running trend outside eclipses
D=[];
for s in(98,107):
    d=np.load(f'lc4/{t}_{s}.npz');D.append((d['t'],d['f'].astype(float)/np.nanmedian(d['f'])))
tt=np.concatenate([a for a,b in D]);yy=np.concatenate([b for a,b in D]);g=np.isfinite(yy);tt,yy=tt[g],yy[g]
b=np.floor(tt*144).astype(int);u,i=np.unique(b,return_inverse=True);T=np.bincount(i,tt)/np.bincount(i);Y=np.array([np.median(yy[i==k]) for k in range(len(u))])
def ecl(P,T0,hw):return abs(((T-T0)/P+.5)%1-.5)*P<hw
PA,TA,PB,TB=8.5566,3993.18,5.2806,3991.19
from scipy.ndimage import median_filter
def secs(P,T0,other,name):
    m=Y.copy();x=((T-T0)/P)%1;k=~other;n=int(P*48);i=(x*n).astype(int);f=np.array([np.median(m[k&(i==j)]) if (k&(i==j)).sum()>1 else np.nan for j in range(n)]);o=np.argsort(np.where(np.isfinite(f),f,9));c=(np.arange(n)+.5)/n
    far=[j for j in o if min(c[j],1-c[j])*P>.35];print(name,'main %.3f at 0; next deepest elsewhere %.3f at phase %.3f'%(np.nanmin(f),f[far[0]],c[far[0]]),'typical',np.nanmedian(f).round(4),np.nanstd(f[(c>.1)&(c<.9)]).round(4));return c[far[0]]
from scipy.optimize import minimize_scalar
def refine(P,T0,hw,other):
    # times of single main eclipses by symmetric minimum
    O=[]
    for n in range(int((T.min()-T0)/P)-1,int((T.max()-T0)/P)+2):
        c=T0+n*P;k=(abs(tt-c)<hw*1.6)
        if k.sum()<150 or (abs(((c-other[1])/other[0]+.5)%1-.5)*other[0]<.25):continue
        x,y=tt[k],yy[k];e=abs(x-c)>hw;q=np.polyfit(x[e]-c,y[e],1);z=y/np.polyval(q,x-c);w=np.clip(1-z,0,1);cc=(x*w)[abs(x-c)<hw].sum()/w[abs(x-c)<hw].sum();O.append((n,cc,1-np.sort(z)[:15].mean()))
    O=np.array(O);p=np.polyfit(O[:,0],O[:,1],1);print('  eclipses',[(round(a,2),round(100*d,1)) for _,a,d in O],'P %.5f T0 %.4f scatter %.0f s'%(p[0],p[1],np.std(O[:,1]-np.polyval(p,O[:,0]))*86400));return p
a=refine(PA,TA,.10,(PB,TB));b_=refine(PB,TB,.09,(PA,TA));PA,TA=a;PB,TB=b_
sB=secs(PB,TB,ecl(PA,TA,.12),'pair B');sA=secs(PA,TA,ecl(PB,TB,.1)|ecl(PB,TB+sB*PB,.1),'pair A')
g=rd('93373156x');t_,f,e=g.T;y=f/np.median(f);print('Gaia visits',len(y),'scatter',np.std(y).round(4),'faintest:')
for j in np.argsort(y)[:8]:
    xa=((t_[j]-TA)/PA+.5)%1-.5;xb=((t_[j]-TB)/PB+.5)%1-.5;print('   BTJD %.2f %.3f  hours from A main %.1f second %.1f | B main %.1f second %.1f'%(t_[j],y[j],xa*PA*24,(((t_[j]-TA)/PA-sA+.5)%1-.5)*PA*24,xb*PB*24,(((t_[j]-TB)/PB-sB+.5)%1-.5)*PB*24))
print('periods',PA,TA,sA,PB,TB,sB);np.save('out/t933.npy',[PA,TA,sA,PB,TB,sB]);np.savez('out/t933_lc.npz',T=T,Y=Y)
pix.run(t,PA,TA,PB,TB,[98,107],st[1],st[2])
