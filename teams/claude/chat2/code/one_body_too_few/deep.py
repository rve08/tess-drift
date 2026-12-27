"""TIC 313490382: how long is the second wave, and can half of the telescopes predict the other half?"""
from run import *
k='G5865138280773978752';R=json.load(open(D+'r8.json'))[k];W2[k]=R['w2'];L=R['L'];t,y,e,ec=arr(L);ec=ec.astype(int);sc=R['sc'];m,A,_=gaia(k);tm=t.mean()
def kfit(t,y,e,ec,lap,ecc,T0,q0,use3=True):
    x=(t-tm)/1000;B=[np.ones(len(t)),x];dv=np.where(ec==1,.5,np.where(ec==0,-.5,W2[k]))
    if (ec<2).sum()>3: B+=[dv,dv*x]
    E=kep(tau*(t-T0)/lap,ecc);B+=[np.cos(E)-ecc,np.sqrt(1-ecc**2)*np.sin(E)];B=np.array(B).T
    def lin(q): X=np.c_[B,delay(t,m+A@q)];c,*_=np.linalg.lstsq(X/e[:,None],y/e,rcond=None);return X,c
    z=least_squares(lambda q:np.r_[(y-(lambda XC:XC[0]@XC[1])(lin(q)))/e,q],q0,max_nfev=25);X,c=lin(z.x);return 2*z.cost,c,z.x,X
q0=np.zeros(7);es=e*1.0;res=[]
for lap in np.geomspace(5500,20000,30):
    b=(1e9,)
    for ecc in(0.,.15,.3,.45,.6):
        for T0 in (np.arange(8)/8*lap if ecc else [0.]):
            r=kfit(t,y,es,ec,lap,ecc,T0,q0)
            if r[0]<b[0]: b=(r[0],ecc,T0,np.hypot(*r[1][-3:-1]),r[1][-1],r[2])
    res.append((lap,)+b)
c0=min(r[1] for r in res);n=len(t);s2=max(1,c0/(n-11));print('best chi2 %.0f for %d points; errors stretched by %.2f'%(c0,n,np.sqrt(s2)))
for r in res: print('lap %.0f d (%.1f yr) dchi2 %.1f e %.2f amp %.0f s, Gaia clock s %.2f'%(r[0],r[0]/365.25,(r[1]-c0)/s2,r[2],r[4],r[5]))
tel=np.array([l[4][0] for l in L]);
for a,b in((['A','G'],['S','T']),(['A','S'],['G','T']),(['A','T'],['G','S'])):
    i=np.isin(tel,a);j=np.isin(tel,b);best=None
    for lap in np.geomspace(5500,14000,15):
        r=kfit(t[i],y[i],es[i],ec[i],lap,0.,0.,q0)
        if best is None or r[0]<best[0]: best=(r[0],lap)+r[1:]
    print('fit on',a,'lap %.0f amp %.0f s chi2 %.0f of %d'%(best[1],np.hypot(*best[2][-3:-1]),best[0],i.sum()))
