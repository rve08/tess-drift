import numpy as np,pandas as pd,sys
from scipy.optimize import least_squares
sys.path.insert(0,'teams/deepseek2'); import leads_oc_models as om
for tic in ['238878215','76748236']:
    d,t,oc,sig=om.get(tic,'QLP'); oc=oc*86400
    rows=[(t[i],oc[i],max(15.0,sig[i])) for i in range(len(t))]
    for band in ['g','V']:
        a=pd.read_csv(f'teams/deepseek2/lead_{tic}_asassn_{band}_season.csv')
        for i,r in a.iterrows():
            if r.n>=100: rows.append((r.t,r.oc_s,150.0))
    rows=np.array(rows); tt,oo,ss=rows.T; tref=tt.mean()
    def res(x):
        P,A,B,c0,c1=x; th=2*np.pi*(tt-tref)/P
        return (oo-(c0+c1*(tt-tref)+A*np.cos(th)+B*np.sin(th)))/ss
    # grid P
    best=[]
    for P in np.exp(np.linspace(np.log(600),np.log(30000),200)):
        x0=[P,0,0,0,0]; rr=least_squares(res,x0,max_nfev=500); best.append((np.sum(rr.fun**2),P,rr.x,np.std(rr.fun*ss)))
    best.sort(key=lambda z:z[0])
    print('\n===',tic,'n',len(tt))
    for z in best[:8]: print('  P %.0f chi2 %.0f rms %.0f s A %.0f x %s'%(z[1],z[0],z[3],np.hypot(z[2][1],z[2][2]),np.round(z[2],2)))
