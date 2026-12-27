# V516 Cam: two limb-darkened discs on a stretched orbit, fitted to both eclipses at once. Gives the true stretch and direction, so the true turning rate, and star sizes for the tides.
import sys,json,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import shared as sh
from scipy.optimize import least_squares
r=sh.R[365936982][1];z=dict(np.load('/home/claude/tess/lc/365936982.npz'));t,f,s=z['t'],z['f'],z['s'];ok=np.isfinite(t)&np.isfinite(f);t,f,s=t[ok],f[ok],s[ok];P=r['P'];p,q=np.array(r['pri']),np.array(r['sec']);EP=[[14,20,21],[40,41,47,48,53],[60,74,75]]
def ring(d,R,ro,u1,u2,n=70):
    """share of the light of a disc (radius R, limb darkening) hidden by a disc of radius ro at distance d"""
    x=(np.arange(n)+.5)/n;rho=x*R;mu=np.sqrt(1-x**2);I=1-u1*(1-mu)-u2*(1-mu)**2;w=I*x/np.sum(I*x);d=np.maximum(np.asarray(d)[:,None],1e-9);c=(rho[None]**2+d**2-ro**2)/(2*rho[None]*d);return (np.arccos(np.clip(c,-1,1))/np.pi)@w
def kep(M,e):
    E=M+e*np.sin(M)
    for _ in range(25):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def geom(ph,ec,es,ci):
    """projected separation (units of a) at orbital phase ph counted from the main eclipse"""
    e=np.hypot(ec,es);w=np.arctan2(es,ec);nu0=np.pi/2-w;E0=2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(nu0/2));M0=E0-e*np.sin(E0);E=kep((M0+2*np.pi*ph+np.pi)%(2*np.pi)-np.pi,e);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));R=1-e*np.cos(E);return R*np.sqrt(1-(1-ci**2)*np.sin(nu+w)**2),np.sin(nu+w)
# binned data per epoch; second eclipse phases counted from the main eclipse of the same epoch
D=[]
for k,S in enumerate(EP):
    m=np.isin(s,S);a=p[np.isin(p[:,0],S)];T0=np.average(a[:,2]-a[:,1]*P,weights=1/a[:,3]**2);ph=((t[m]-T0)/P+.25)%1-.25;y=f[m];c2=np.average(q[np.isin(q[:,0],S)][:,2]-q[np.isin(q[:,0],S)][:,1]*P,weights=1/q[np.isin(q[:,0],S)][:,3]**2)-T0
    for c,W,n in((0.,4./24/P,120),(c2/P,4.5/24/P,90)):
        x=ph-c;g=np.abs(x)<W;i=((x[g]+W)/(2*W)*n).astype(int);yb=np.array([np.median(y[g][i==j]) if (i==j).sum()>4 else np.nan for j in range(n)]);nb=np.array([(i==j).sum() for j in range(n)]);xb=(np.arange(n)+.5)/n*2*W-W+c;sg=1.25*1.48*np.median(np.abs(np.diff(y[g])))/1.41/np.sqrt(np.maximum(nb,1));h=np.isfinite(yb);D.append((k,c==0.,xb[h],yb[h],np.hypot(sg[h],6e-5),W,c))
def model(v,full=False):
    r1,r2,ci,es,J,u1,l3=v[:7];ecs=v[7:10];out=[];Ls=1.;chi=[]
    F1=1.*r1**2*(1-u1/3-.25/6);F2=J*r2**2*(1-.45/3-.15/6);tot=(F1+F2)/(1-l3)
    for k,main,x,y,e,W,c in D:
        d,sn=geom(x,ecs[k],es,ci);h=np.where(sn>0,ring(d,r1,r2,u1,.25)*F1,ring(d,r2,r1,.45,.15)*F2)/tot;m=1-h;xx=(x-c)/W;X=np.c_[m,m*xx,m*xx**2]/e[:,None];b=np.linalg.lstsq(X,y/e,rcond=None)[0];chi.append(y/e-X@b)
    return np.concatenate(chi)
best=None
for r1 in(.09,.13):
    for r2 in(.05,.08):
        for ci in(.06,.12):
            for es in(-.03,.03,.1):
                S=least_squares(model,[r1,r2,ci,es,.08,.25,.0,.194,.193,.192],loss='soft_l1',bounds=([.03,.02,0,-.35,.0,.0,-.02,.1,.1,.1],[.25,.2,.3,.35,1.,.7,.9,.3,.3,.3]),x_scale=[.01,.01,.02,.02,.02,.1,.05,1e-3,1e-3,1e-3])
                if best is None or S.cost<best.cost:best=S
v=best.x;n=len(best.fun);c2=np.sum(best.fun**2);C=np.linalg.pinv(best.jac.T@best.jac)*max(c2/(n-10),1);e=np.sqrt(np.diag(C));print('chi2 %.0f for %d'%(c2,n-10))
for nm,a,b in zip('r1/a r2/a cos_i e_sinw J u1 third_light ecosw_2019 ecosw_2021 ecosw_2023'.split(),v,e):print('  %-11s %.5f +- %.5f'%(nm,a,b))
# e sin w scan
print('scan of e sin w:',end=' ')
for es in np.arange(-.08,.17,.02):
    S=least_squares(lambda u:model(np.r_[u[:3],es,u[3:]]),np.delete(v,3),loss='soft_l1',bounds=([.03,.02,0,.0,.0,-.02,.1,.1,.1],[.25,.2,.3,1.,.7,.9,.3,.3,.3]),x_scale=[.01,.01,.02,.02,.1,.05,1e-3,1e-3,1e-3]);print('%.2f:%.0f(r1 %.3f i %.1f)'%(es,np.sum(S.fun**2),S.x[0],np.degrees(np.arccos(S.x[2]))),end=' ')
print();rate=-4.215e-4*np.pi/2;ee=np.hypot(v[8],v[3])
for es in(v[3]-2*e[3],v[3],v[3]+2*e[3]):
    w=abs(rate/es);print('e sin w %.3f: turning %.2f deg/yr, main eclipse would bend by %.0f s'%(es,np.degrees(w),.194*P*86400/np.pi*(w*2.27)**2/2))
M=1.55+.75;a=(M*(P/365.25)**2)**(1/3)*215.03;q_=.75/1.55;f2=(1+1.5*ee**2+ee**4/8)/(1-ee**2)**5;k2=.0035;tide=360*k2*v[0]**5*(15*q_*f2+(1+q_)*(1+ee)/(1-ee)**3/(1-ee**2)**2)*365.25/P;gr=np.degrees(6*np.pi*6.6743e-11*M*1.98847e30/(a*6.957e8*2.99792458e8**2*(1-ee**2)))*365.25/P;print('stars of %.2f and %.2f Suns in radius (a %.1f); relativity %.3f, tides about %.3f deg/yr'%(v[0]*a,v[1]*a,a,gr,tide))
json.dump(dict(v=v.tolist(),e=e.tolist()),open('data/v516fit.json','w'))
