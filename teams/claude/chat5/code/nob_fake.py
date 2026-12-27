import sys;sys.path.insert(0,'code')
from nob_o import *
def fake(a):
    t,s=a;r=pickle.load(open(f'nob/orbg/{t}.pkl','rb'));S=fit_(t);R=r['R'].copy();rng=np.random.default_rng(1000*s+t%997);P=float(np.exp(rng.uniform(np.log(100),np.log(6000))));e=rng.uniform(0,.8);M=rng.uniform(2,12);q=rng.uniform(.35,.65);K=499.005*(M*(P/365.25)**2)**(1/3)*np.sqrt(1-rng.uniform(0,.75)**2)
    p=(P,e,rng.uniform(),rng.uniform(0,2*np.pi),K,q);R[:,2]=curveg(p,R[:,0]-r['Tm'],R[:,1],*S['P'])+rng.normal(size=len(R))*R[:,3]*np.sqrt(max(r['s2'],1))
    x=fullg(t,R=(R,r['Tm'],r['sl']),npol=60);return t,s,P,e,x['best'][0],x['gap'],x['chi']/x['dof'],x['low'],x['high']
