# RULE_depth_changes.md applied to my own per-sector depth and width factors
import sys;sys.path.insert(0,'code')
from depth_search import *
def clean(d,col,err):
    """drop sectors whose fit is clearly broken (error 8 times the star's median error), never on the value itself"""
    q=np.isfinite(d[col])&np.isfinite(d[err])&(d[err]>0)&(d.n>=1);d=d[q];return d[d[err]<8*d[err].median()+1e-4]
def series(d,which):
    if which=='lnw':d=clean(d,'lnw','ew');return d,d.lnw.values,np.hypot(d.ew.values,2e-4)
    if which=='lnA':d=clean(d[d.A>0],'A','eA');return d,np.log(d.A.values),np.hypot(d.eA.values/d.A.values,5e-4)
    if which=='lnS':d=clean(d[d.A_sap>0],'A_sap','eA_sap');return d,np.log(d.A_sap.values),np.hypot(d.eA_sap.values/d.A_sap.values,5e-4)
def search(W,which,n=10000):
    R=[]
    for (t,ty),d in W.groupby(['tic','type']):
        d,y,e=series(d.sort_values('sector'),which);k=len(d);span=np.ptp(d.t.values) if k else 0;r=dict(tic=t,type=ty,q=which,n=k,span=span,depth=d.depth0.iloc[0] if k else np.nan,med_err=float(np.median(e)) if k else np.nan,oor=float(d.oor.median()) if k else np.nan)
        if k>=8 and span>=700:r.update(par(d.t.values,y,e,seed=int(t)%2**31,n=n))
        R.append(r)
    return pd.DataFrame(R)
if __name__=='__main__':
    W=pd.read_csv('out/width.csv');print(len(W),W.tic.nunique())
    R=pd.concat([search(W,k) for k in('lnA','lnS','lnw')]);R.drop(columns='coef').to_csv('out/tilt_search.csv',index=False)
    for k,th in(('lnA',.03),('lnS',.03),('lnw',.01)):
        q=R[(R.q==k)&R.p.notna()];L=q[(q.p<=.001)&(q.pp>=th)];print(k,'searched',len(q),'stars',q.tic.nunique(),'leads',len(L),'stars',L.tic.nunique(),'median jitter p/s',q.groupby('type').jit.median().round(5).to_dict())
    L=R[(R.q=='lnw')&(R.p<=.001)&(R.pp>=.01)].sort_values('pp',ascending=False);print(L.drop(columns='coef').round(5).to_string())
