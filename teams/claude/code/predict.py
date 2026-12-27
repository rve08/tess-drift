# Predictions for sectors NOT used in any fit, written before those data are downloaded.
import sys,json,numpy as np,hashlib;sys.path.insert(0,'claude');import ltte as L
from scipy.optimize import least_squares
MID={27:2049.,28:2074.,29:2101.,30:2130.,33:2214.,36:2293.,37:2320.,39:2376.,69:3195.,86:3650.}
C={'32000625':([746.7,384.8,1144.2],[27,28,29,30,33,36,37,39]),'396486931':([582.4,1388.2],[69,86])}
def fit(t,P,fn='claude/times_extended.csv'):
    T,y,e,s=L.load(t,'ps',fn);w=1/np.hypot(e,5);b=None
    for e0 in(.1,.4,.8):
        for ph in np.arange(0,1,.2):
            r=least_squares(lambda p:L.sol(T,y,w,s,*p)[0],[P,e0,T[0]+ph*P],bounds=([P*.9,0,-1e5],[P*1.1,.85,1e5]),x_scale=[P*.01,.05,P*.05])
            if b is None or r.cost<b.cost:b=r
    return T,y,e,s,b
def model(t,T,B,x):
    q=L.base(np.asarray(t,float),*x);return B[0]+B[1]*(np.asarray(t,float)-T.mean())/1000+q[0]*B[-2]+q[1]*B[-1]
if __name__=='__main__':
    out={}
    for t,(Ps,S) in C.items():
        for P in Ps:
            T,y,e,s,b=fit(t,P);w=1/np.hypot(e,5);B=L.sol(T,y,w,s,*b.x)[2];sc=max(1,np.sqrt(2*b.cost/(len(T)-8)));m=y-L.sol(T,y,w,s,*b.x)[0]/w;rng=np.random.default_rng(1);D=[]
            for _ in range(60):
                yy=m+sc*rng.normal(size=len(y))/w;r=least_squares(lambda p:L.sol(T,yy,w,s,*p)[0],b.x,bounds=([P*.9,0,-1e5],[P*1.1,.85,1e5]),x_scale=[P*.01,.05,P*.05]);D.append(model([MID[q] for q in S],T,L.sol(T,yy,w,s,*r.x)[2],r.x))
            p=model([MID[q] for q in S],T,B,b.x);out[f'{t}|{b.x[0]:.0f}d']={str(q):[round(v),round(d)] for q,v,d in zip(S,p,np.std(D,0))};print(t,f'P={b.x[0]:.0f} chi2={2*b.cost:.0f} predicted primary O-C (s):',{q:f'{v:.0f}+-{d:.0f}' for q,v,d in zip(S,p,np.std(D,0))},flush=True)
    j=json.dumps(out,sort_keys=True);open('data/predictions.json','w').write(j);print('sha256',hashlib.sha256(j.encode()).hexdigest())
