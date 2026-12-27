import sys,numpy as np;sys.path.insert(0,'/home/claude/rv/et');import posfit;from posfit import design,TI
from scipy.optimize import least_squares
sid=sys.argv[1];lo,hi=float(sys.argv[2]),float(sys.argv[3]);V=posfit.load(f'/home/claude/rv/et/astro/{sid}_EPOCH_ASTROMETRY.csv');t,psi,pf,w,e=np.array([v[:5] for v in V]).T;print(len(t),'visits; multipeak',sum('t' in v[5].lower() for v in V),'blended',sum('t' in v[6].lower() for v in V))
def res(orb,k,ret=False):
    X=design(t[k],psi[k],pf[k],orb);q=np.linalg.lstsq(X,w[k],rcond=None)[0];r=w[k]-X@q;return (r,q) if ret else r
k=np.ones(len(t),bool)
for poly in(1,2,3):
    X=design(t,psi,pf,poly=poly);q=np.linalg.lstsq(X,w,rcond=None)[0];print('degree',poly,'rms %.3f mas'%np.std(w-X@q))
Ps=1/np.arange(1/hi,1/lo,.15/np.ptp(t))
def scan(k):
    O=[]
    for P in Ps:
        for e0 in(.1,.5):
            for j in range(4):
                try:s=least_squares(res,[P,e0,1000+j*P/4],args=(k,),bounds=([P*.93,0,-1e5],[P*1.07,.93,1e5]),x_scale=[P*.01,.1,P*.05],max_nfev=30,loss='soft_l1',f_scale=.3)
                except Exception: continue
                O.append((s.cost,*s.x))
    return sorted(O)
O=scan(k);b=O[0];r,q=res(b[1:],k,True);mad=1.48*np.median(abs(r));k=abs(r)<5*mad;print('outliers',(~k).sum());O=scan(k);seen=[]
for o in O:
    if all(abs(np.log(o[1]/s))>.05 for s in seen):
        seen.append(o[1]);r,q=res(o[1:],k,True);a,i,om,Om=TI(*q[-4:]);print('  P %.1f e %.2f tp %.1f rms %.3f mas | w %.0f i %.0f node %.0f a %.2f mas = %.3f AU plx %.2f'%(*o[1:],r.std(),om,i,Om,a,a/q[2],q[2]))
    if len(seen)>=6: break
b=O[0];rng=np.random.default_rng(1);B=[];idx=np.where(k)[0]
for _ in range(300):
    j=rng.choice(idx,len(idx));s=least_squares(res,b[1:],args=(j,),bounds=([b[1]*.8,0,-1e5],[b[1]*1.2,.93,1e5]),x_scale=[b[1]*.01,.1,b[1]*.05],max_nfev=40);r,q=res(s.x,j,True);a,i,om,Om=TI(*q[-4:]);B.append((*s.x,om,i,Om,a,a/q[2],q[2]))
B=np.array(B);r,q=res(b[1:],k,True);a,i,om,Om=TI(*q[-4:])
for n,x,c in zip(('P','e','tp','w','i','node','a_mas','a_AU','plx'),(*b[1:],om,i,Om,a,a/q[2],q[2]),B.T):
    if n in('w','node'): c=(c-x+90)%180-90+x
    print('%6s %.3f  68%%: %.3f .. %.3f'%(n,x,*np.percentile(c,[16,84])))
