import numpy as np,pandas as pd,sys
from scipy.optimize import least_squares
sys.path.insert(0,'teams/deepseek2'); import leads_oc_models as om
for tic in ['238878215','76748236']:
    d,t,oc,sig=om.get(tic,'QLP'); oc=oc*86400
    groups=[np.zeros(len(t),int)]; tt=[t]; oo=[oc]; ss=[np.full(len(t),20.0)]
    for gi,band in enumerate(['g','V'],1):
        a=pd.read_csv(f'teams/deepseek2/lead_{tic}_asassn_{band}_season.csv'); a=a[a.n>=100]
        tt.append(a.t.to_numpy()); oo.append(a.oc_s.to_numpy()); ss.append(np.full(len(a),150.0)); groups.append(np.full(len(a),gi))
    tt=np.concatenate(tt); oo=np.concatenate(oo); ss=np.concatenate(ss); groups=np.concatenate(groups)
    tref=tt.mean()
    def res(x):
        P,A,B,c1=x[:4]; offs=x[4:]
        th=2*np.pi*(tt-tref)/P
        return (oo-(offs[groups]+c1*(tt-tref)+A*np.cos(th)+B*np.sin(th)))/ss
    best=[]
    for P in np.exp(np.linspace(np.log(800),np.log(30000),120)):
        x0=[P,0,0,0,0,0,0]; r=least_squares(res,x0,max_nfev=500); best.append((np.sum(r.fun**2),P,r.x,np.std(r.fun*ss)))
    best.sort(key=lambda z:z[0])
    print('\n===',tic,'n',len(tt))
    for z in best[:12]: print('  P %.0f chi2 %.1f rms %.0f s A %.0f x %s'%(z[1],z[0],z[3],np.hypot(z[2][1],z[2][2]),np.round(z[2],1)))
