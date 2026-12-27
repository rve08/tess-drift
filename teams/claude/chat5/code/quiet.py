# How restless is the light outside eclipse, after removing the star's average orbital curve? (5-95% range, median over sectors)
import sys,glob,pickle;sys.path.insert(0,'code')
from common import *
CK=pickle.load(open('data/clocks.pkl','rb'))
def ph(t,T0,P):return (t-T0+P/2)%P-P/2
def one(t):
    o=CK[t]
    if not o['ck'] or 'p' not in o['ck'] or not o['x'] or not o['x'][0]:return None
    T,hw,cs=o['x'];hw=hw/24;ck=o['ck'];T0,P=ck['p'][:2];T,F,S=[],[],[]
    for f in glob.glob(f'lc4/{t}_*.npz'):
        z=np.load(f);y=z['sap'].astype(float);q=np.isfinite(y)&(y>0);x=ph(z['t'],T0,P);x2=ph(z['t'],T0+(cs if 's' in ck else P/2),P);q&=(np.abs(x)>1.3*hw)&(np.abs(x2)>1.3*hw)
        if q.sum()<400:continue
        y=y/np.median(y[q]);i=np.where(q)[0][::8];T.append(z['t'][i]);F.append(y[i]);S.append(np.full(len(i),int(z['meta'][0])))
    if not T:return None
    T,F,S=map(np.concatenate,(T,F,S));a=2*np.pi*(T-T0)/P;M=np.column_stack([np.ones_like(a)]+[g(k*a) for k in(1,2,3) for g in(np.cos,np.sin)]);k=np.ones(len(F),bool)
    for _ in range(4):c=np.linalg.lstsq(M[k],F[k],rcond=None)[0];r=F-M@c;s=1.4826*np.median(np.abs(r[k]-np.median(r[k])));k=np.abs(r)<5*s+1e-4
    return dict(tic=t,restless=float(np.median([np.ptp(np.percentile(r[S==s],[5,95])) for s in np.unique(S)])),orbital=float(np.ptp(M@c)))
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(1) as p:R=[r for r in p.imap_unordered(one,[t for t in CK]) if r]
    pd.DataFrame(R).to_csv('out/quiet.csv',index=False);print(len(R),pd.DataFrame(R).describe().to_string())
