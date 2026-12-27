# Search A of RULE_depth_changes.md on claude1's depths.csv
import sys;sys.path.insert(0,'code')
from common import *
def jitter(y,e):
    """extra scatter for a constant model, maximum likelihood on a grid"""
    g=np.r_[0,np.geomspace(1e-4,1.,160)];best=None
    for s in g:
        w=1/(e*e+s*s);m=(w*y).sum()/w.sum();L=(w*(y-m)**2-np.log(w)).sum()
        if best is None or L<best[0]:best=(L,s)
    return best[1]
def par(t,y,e,deg=2,n=10000,seed=0):
    """constant -> parabola: chi2 drop, shuffle p, fitted peak-to-peak, fit"""
    s=jitter(y,e);w=1/np.sqrt(e*e+s*s);x=(t-t.mean())/max(np.ptp(t),1);rng=np.random.default_rng(seed)
    def S(Y,W):          # rows = realisations; weights travel with their values
        o=np.zeros(Y.shape[0]);A=np.stack([np.ones_like(x)]+[x**k for k in range(1,deg+1)],1)
        M=W[:,:,None]*A[None];b=W*Y;H=np.einsum('nij,nik->njk',M,M);r=np.einsum('nij,ni->nj',M,b);c1=(b*b).sum(1)-np.einsum('nj,nj->n',r,np.linalg.solve(H,r[:,:,None])[:,:,0])
        c0=(b*b).sum(1)-(W*b).sum(1)**2/(W*W).sum(1);return c0-c1
    obs=S(y[None],w[None])[0];cnt=0;
    for k in range(0,n,2000):
        P=np.argsort(rng.random((min(2000,n-k),len(y))),1);cnt+=int((S(y[P],w[P])>=obs-1e-9).sum())
    A=np.stack([x**k for k in range(deg+1)],1);c=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];g=np.linspace(x.min(),x.max(),200);f=np.polyval(c[::-1],g);f0=np.polyval(c[::-1],x)
    return dict(S=float(obs),p=(cnt+1)/(n+1),jit=float(s),pp=float(np.ptp(f)),dir=float(f[-1]-f[0]),coef=c.tolist())
if __name__=='__main__':
    D=pd.read_csv(U+'teams/claude/shared/depths.csv');print(D.shape,D.tic.nunique());D=D[(D.depth_ratio>0)&(D.depth_ratio_err>0)];R=[]
    for (t,ty),d in D.groupby(['tic','type']):
        d=d.sort_values('sector');n=len(d);span=np.ptp(d.mid_time_btjd.values)
        r=dict(tic=t,type=ty,n=n,span=span,depth=d.template_depth.iloc[0],med_err=float((d.depth_ratio_err/d.depth_ratio).median()),oor=float(d.out_of_eclipse_range.median()))
        if n>=8 and span>=700:r.update(par(d.mid_time_btjd.values,np.log(d.depth_ratio.values),(d.depth_ratio_err/d.depth_ratio).values,seed=int(t)%2**31))
        R.append(r)
    R=pd.DataFrame(R);R.to_csv('out/depth_search.csv',index=False);q=R[R.p.notna()];print('searched',q.groupby('type').size().to_dict(),'stars',q.tic.nunique());print('median jitter',q.groupby('type').jit.median().to_dict())
    L=q[(q.p<=.001)&(q.pp>=.03)].sort_values('pp',ascending=False);print('depth leads: rows',len(L),'stars',L.tic.nunique());print(L.drop(columns=['coef']).round(4).to_string())
    print('p<=0.001 with smaller change:',len(q[(q.p<=.001)&(q.pp<.03)]))
