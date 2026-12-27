"""is ONE free orbit, not tied to Gaia, enough?"""
from run import *
R=json.load(open(D+'r8.json'));T=json.load(open(D+'tic.json'))
def one(k):
    r=R[k];W2[k]=r['w2'];t,y,e,ec=arr(r['L']);ec=ec.astype(int);tm=t.mean();x=(t-tm)/1000;dv=np.where(ec==1,.5,np.where(ec==0,-.5,r['w2']));B0=[np.ones(len(t)),x]+([dv,dv*x] if (ec==1).sum()>=3 else [dv]);B0=np.array(B0).T
    def lin(p,bend=False):
        lap,ecc,T0=np.exp(p[0]),.97/(1+np.exp(-p[1])),p[2];E=kep(tau*(t-tm)/lap-T0,ecc);X=np.c_[B0,np.cos(E)-ecc,np.sqrt(1-ecc**2)*np.sin(E)]
        if bend: X=np.c_[X,x*x]
        c,*_=np.linalg.lstsq(X/e[:,None],y/e,rcond=None);return X,c
    out=[]
    for bend in(False,True):
        best=None
        for lap in np.geomspace(250,16000,34):
            c=min(((np.sum(((y-(lambda q:q[0]@q[1])(lin((np.log(lap),ee,T0),bend)))/e)**2),ee,T0) for ee in(-3.,-.5,.6) for T0 in np.arange(8)/8*tau),key=lambda z:z[0])
            if best is None or c[0]<best[0]*3:
                z=least_squares(lambda p:(y-(lambda q:q[0]@q[1])(lin(p,bend)))/e,(np.log(lap),c[1],c[2]),max_nfev=60,bounds=((np.log(150),-6,-20),(np.log(30000),4,20)))
                if best is None or 2*z.cost<best[0]: best=(2*z.cost,z.x,lin(z.x,bend)[1])
        i=-3 if bend else -2;out.append((best[0],np.exp(best[1][0]),.97/(1+np.exp(-best[1][1])),np.hypot(best[2][i],best[2][i+1]),B0.shape[1]+5+bend))
    return k,out
if __name__=='__main__':
    K=[k for k,v in R.items() if 'fail' not in v and v['bic'][0]-min(v['bic'][1:])>10 and v['best']>1 and v['seas']>=4]
    with ProcessPoolExecutor(2) as ex:
        for k,o in ex.map(one,K):
            v=R[k];n=v['n'];s2=v['sc']**2;b=[o[0][0]/s2+o[0][4]*np.log(n),o[1][0]/s2+o[1][4]*np.log(n)];print(T[k]['tic'],'chi stories',[round(c) for c in v['chi']],'| one free orbit: chi %.0f lap %.0f e %.2f amp %.0f | free orbit + bend: chi %.0f lap %.0f e %.2f amp %.0f'%(o[0][0],o[0][1],o[0][2],o[0][3],o[1][0],o[1][1],o[1][2],o[1][3]),'| Gaia lap %.0f K %.0f'%(v['lap3'],v['K']),'BIC: Gaia+best %.0f, one free %.0f, free+bend %.0f'%(min(v['bic']),b[0],b[1]),flush=True)
