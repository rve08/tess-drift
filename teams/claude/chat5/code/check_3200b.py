# 32000625: honest period scan of the positions, robustness of the stretch, and one own fit to times + speeds + positions
import sys;sys.path.insert(0,'code')
from check_3200 import *
import pandas as pd
f=.308;k=np.ones(len(V),bool);p=P2(V,f)
print('period scan (best chi2 at fixed period, any e up to 0.9):',flush=True)
for P in(400,500,600,650,700,720,737,745,750,760,780,820,900,1000):
    b=min(least_squares(lambda q:res(p,[np.log(P),q[0],q[1]]),[e,ph/8.],bounds=([0,-50],[.9,50]),x_scale=[.1,.05],max_nfev=60).cost*2 for e in(.2,.6) for ph in range(8));print('  %d d: %.0f'%(P,b),end='')
print();print('stretch fixed:',end='')
for e in(.2,.35,.5,.6,.7,.8,.9):
    r=min((least_squares(lambda q:res(p,[q[0],e,q[1]]),[np.log(745),ph/8.],bounds=([np.log(600),-50],[np.log(900),50]),x_scale=[.02,.05],max_nfev=60) for ph in range(8)),key=lambda r:r.cost);print('  e %.2f: chi2 %.0f P %.0f'%(e,2*r.cost,np.exp(r.x[0])),end='')
print()
# leave one visit out: does one visit make the high stretch?
print('one visit left out, stretch and chi2 gain against e = 0.5:',end='')
for j in range(len(V)):
    kk=k.copy();kk[j]=False;q=P2(V,f,0,kk);r=min((least_squares(lambda z:res(q,z),[np.log(740),e,ph/6.],bounds=([np.log(600),0,-50],[np.log(900),.9,50]),x_scale=[.02,.1,.05],max_nfev=60) for ph in range(6) for e in(.4,.8)),key=lambda r:r.cost);r5=min((least_squares(lambda z:res(q,[z[0],.5,z[1]]),[np.log(745),ph/6.],bounds=([np.log(600),-50],[np.log(900),50]),x_scale=[.02,.05],max_nfev=60) for ph in range(6)),key=lambda r:r.cost)
    if 2*(r5.cost-r.cost)<9:print(' without visit at %.0f: e %.2f gain %.1f P(e=.5) %.0f;'%(V[j,0],r.x[1],2*(r5.cost-r.cost),np.exp(r5.x[0])),end='')
print()
# own joint fit
C_=299792.458;d=pd.concat([pd.read_csv('/mnt/user-data/uploads/tess-drift/teams/claude/'+x) for x in('times.csv','times_extended.csv')]);d=d[d.tic==32000625];print('times',len(d),d.type.value_counts().to_dict());rv=pd.read_csv('/mnt/user-data/uploads/tess-drift/teams/claude/rvs_all.csv');rv=rv[(rv.tic==32000625)&rv.valid.astype(str).str.lower().eq('true')];print('speeds',len(rv))
tt,oc,oe,sec=d.time_btjd.values,d.oc_seconds.values,d.err_seconds.values,(d.type=='s').values;rt,rvv,re=rv.t_btjd_tdb.values,rv.rv_kms.values,rv.rv_err_kms.values
def model(q,st,sr):
    lP,e,Tp,w,i=q;P=np.exp(lP);R=[]
    X,Y=ap.kep(tt,P,e,Tp);g=np.sin(w)*X+np.cos(w)*Y;W=1/np.hypot(oe,st);A=np.c_[~sec,sec,(tt-2600)/1000,g]*W[:,None];z=np.linalg.lstsq(A,oc*W,rcond=None)[0];R.append(oc*W-A@z);kl=z[3]      # delay of the pair = kl * z-shape of the third star (kl<0)
    M=2*np.pi*((rt-Tp)/P%1);E=M+e*np.sin(M)
    for _ in range(50):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));W=1/np.hypot(re,sr);A=np.c_[np.ones_like(rt),np.cos(w+nu)+e*np.cos(w)]*W[:,None];y=np.linalg.lstsq(A,rvv*W,rcond=None)[0];R.append(rvv*W-A@y)
    X,Y=ap.kep(p.t,P,e,Tp);cw,sw,ci=np.cos(w),np.sin(w),np.cos(i);u=X*cw-Y*sw;v=ci*(X*sw+Y*cw);H=p.pr(np.c_[u*p.c+v*p.s,-v*p.c+u*p.s]);x=np.linalg.lstsq(H,p.y,rcond=None)[0];R.append((p.y-H@x)[p.keep]);return R,kl,y,x
def fit(use,st=14.,sr=2.):
    best=None
    for w in np.arange(0,2*np.pi,np.pi/3):
        for i in(1.2,1.9):
            for e in(.4,.6):
                r=least_squares(lambda q:np.concatenate([r for r,u in zip(model(q,st,sr)[0],use) if u]),[np.log(748),e,1955,w,i],bounds=([np.log(600),0,1500,-10,0],[np.log(900),.92,2400,10,np.pi]),x_scale=[.01,.1,20,.2,.2],max_nfev=60)
                if best is None or r.cost<best.cost:best=r
    return best
st,sr=14.,2.
for _ in range(4):
    b=fit((1,1,1),st,sr);R,kl,y,x=model(b.x,st,sr);ct,cr=(R[0]**2).sum()/(len(tt)-6),(R[1]**2).sum()/(len(rt)-3);st*=ct**.5;sr*=cr**.5 if cr>1 else .8
names=('times','speeds','positions')
for lab,use in (('all three',(1,1,1)),('times + speeds',(1,1,0)),('positions',(0,0,1)),('times',(1,0,0)),('speeds',(0,1,0))):
    b=fit(use,st,sr);R,kl,y,x=model(b.x,st,sr);J=b.jac;Cv=np.linalg.pinv(J.T@J);s=np.sqrt(np.diag(Cv));P=np.exp(b.x[0]);print('%-15s chi2 %.1f | P %.1f+-%.1f e %.3f+-%.3f Tp %.0f+-%.0f w %.0f+-%.0f i %.0f+-%.0f | chi2 per set %s'%(lab,2*b.cost,P,P*s[0],b.x[1],s[1],b.x[2],s[2],np.degrees(b.x[3])%360,np.degrees(s[3]),np.degrees(b.x[4]),np.degrees(s[4]),[round((r**2).sum(),1) for r in R]),flush=True)
    if use==(1,1,1):
        a1=abs(kl)/499.0048;K3=y[1];P_=P;e=b.x[1];si=np.sin(b.x[4]);a3=abs(K3)*P_*86400*np.sqrt(1-e*e)/2/np.pi/1.495978707e8;at=(a1+a3)/si;Mt=at**3/(P_/365.25)**2;m3=Mt*a1/(a1+a3);print('   pair orbit %.3f AU sin i, third star orbit %.3f AU sin i (K %.1f), total %.2f, third star %.2f, pair %.2f Suns; extra scatter times %.0f s speeds %.1f km/s; light centre %.2f mas'%(a1,a3,K3,Mt,m3,Mt-m3,st,sr,np.hypot(*x)))
