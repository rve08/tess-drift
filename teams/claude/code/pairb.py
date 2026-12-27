# TIC 350622185: the 2.62-day pair in detail (eclipse shape, odd against even, second eclipse, humps, timing per year).
import sys,json,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import quad as Q
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.optimize import least_squares
tic='350622185';PA,PB=1.1685709,2.6204995;D=Q.split(tic,PA,PB,nA=400,nB=300,w=3.0);t,s=D['t'],D['s'];y=D['f']-D['A']-D['tr'];pa=D['pa']
# weight down moments inside pair A's eclipses
bi=np.minimum((pa*100).astype(int),99);sc=np.array([1.48*np.median(np.abs((y-D['B'])[bi==k])) for k in range(100)])[bi];good=sc<1.6*np.median(sc);print('usable share outside pair A eclipses %.2f'%good.mean())
t,y,s,sc=t[good],y[good],s[good],sc[good]
ph=((t-D['t0'])/PB)%1;h=np.array([np.average(y[(ph*300).astype(int)==k],weights=1/sc[(ph*300).astype(int)==k]**2) for k in range(300)]);c0=D['t0']+(np.argmin(h)+.5)/300*PB
def model(p,x):   # x in days from mid eclipse, for a trapezoid eclipse
    d,w,g=p;return -d*np.clip((w-np.abs(x))/g,0,1)
def orb(tt,P,T):return ((tt-T)/P+.5)%1-.5
def fit_all(p):
    d,w,g,T,P,a2,b2,a1,b1,ds=p;u=orb(t,P,T);x=u*P;m=model((d,w,g),x)+a2*np.cos(4*np.pi*u)+b2*np.sin(4*np.pi*u)+a1*np.cos(2*np.pi*u)+b1*np.sin(2*np.pi*u);x2=(((u+.5+.5)%1)-.5)*P;m+=model((ds,w,g),x2);return m
k=(y>-.03)&(y<.02)
f=lambda p:((y[k]-fit_all(p)[k]-np.median(y[k]-fit_all(p)[k]))/sc[k])
S=least_squares(f,[.005,.05,.02,c0,PB,-3e-4,0,0,0,1e-4],loss='soft_l1',x_scale=[1e-3,.01,.01,.001,1e-6,1e-4,1e-4,1e-4,1e-4,1e-4]);C=np.linalg.inv(S.jac.T@S.jac);e=np.sqrt(np.diag(C))*2.0   # doubled: neighbouring points are not independent
for n,v,q in zip('depth halfwidth ingress T0 P cos2 sin2 cos1 sin1 depth2'.split(),S.x,e):print('  %-9s %.7g +- %.2g'%(n,v,q))
p=S.x;T,P=p[3],p[4];u=orb(t,P,T);r=y-fit_all(p);n=np.round((t-T)/P).astype(int)
def depth(sel,c=0.):
    x=(((u-c+.5)%1)-.5)*P;i=sel&(np.abs(x)<p[1]*.35);o=sel&(np.abs(x)>p[1]*1.3)&(np.abs(x)<p[1]*3.5);return np.average(y[o],weights=1/sc[o]**2)-np.average(y[i],weights=1/sc[i]**2),1.25*np.sqrt(1/np.sum(1/sc[i]**2)+1/np.sum(1/sc[o]**2))
for nm,sel in(('even dips',n%2==0),('odd dips',n%2==1),('years 1',t<1700),('years 3',(t>2900)&(t<3300)),('years 5',t>3600)):print('  %-10s depth %.4f%% +- %.4f'%(nm,*[100*v for v in depth(sel)]))
sc2=[(c,*depth(np.ones(len(t),bool),c)) for c in np.arange(.08,.93,.01)];d5=depth(np.ones(len(t),bool),.5);oth=np.array([q[1] for q in sc2 if abs(q[0]-.5)>.04]);print('  second eclipse at half an orbit: %.4f%% +- %.4f; same test elsewhere %.4f +- %.4f'%(100*d5[0],100*d5[1],100*oth.mean(),100*oth.std()))
print('  largest values elsewhere:',sorted([(round(100*q[1],4),round(q[0],2)) for q in sc2])[-5:])
# timing of B in groups of sectors, by sliding the fitted trapezoid
G=[]
for lo,hi in((1300,1420),(1420,1540),(1540,1700),(2950,3050),(3050,3250),(3600,3740),(3740,3800),(3850,3960)):
    sel=(t>lo)&(t<hi)&(np.abs(u*P)<.2)
    if sel.sum()<800:continue
    gr=np.arange(-.02,.02,.0002);ch=[]
    for d in gr:
        M=model(p[:3],u[sel]*P-d);q=y[sel];w=1/sc[sel]**2;X=np.c_[np.ones(sel.sum()),u[sel]]*np.sqrt(w)[:,None];z=(q-M)*np.sqrt(w);z=np.clip(z-X@np.linalg.lstsq(X,z,rcond=None)[0],-4,4);ch.append(z@z)
    ch=np.array(ch);j=np.argmin(ch);cv=ch<ch[j]+2.5;G.append((t[sel].mean(),gr[j]*86400,(gr[cv].max()-gr[cv].min())/2*86400,len(np.unique(n[sel]))))
print('  timing of B (s):',' '.join('%d:%.0f+-%.0f(%d)'%(a,b,c,d) for a,b,c,d in G))
json.dump(dict(p=list(map(float,p)),e=list(map(float,e)),G=[list(map(float,g)) for g in G]),open('data/pairb_350622185.json','w'))
fig,a=plt.subplots(1,3,figsize=(24,8));b=np.linspace(-.5,.5,151);i=np.digitize(u,b);m=[np.average(y[i==k],weights=1/sc[i==k]**2) for k in range(1,151)];a[0].plot((b[1:]+b[:-1])/2,np.array(m)*100,'o-',ms=4);a[0].set_title('whole orbit of pair B (percent)')
b=np.linspace(-.18,.18,73);x=u*P
for nm,sel,cc in(('even',n%2==0,'#2a78d6'),('odd',n%2==1,'#eb6834')):i=np.digitize(x[sel],b);a[1].plot((b[1:]+b[:-1])/2*24,[100*np.average(y[sel][i==k],weights=1/sc[sel][i==k]**2) for k in range(1,73)],'o-',c=cc,label=nm)
a[1].legend();a[1].set_title('eclipse, odd and even (hours)');x2=((u%1)-.5)*P;b=np.linspace(-.3,.3,61);i=np.digitize(x2,b);a[2].plot((b[1:]+b[:-1])/2*24,[100*np.average(y[i==k],weights=1/sc[i==k]**2) for k in range(1,61)],'o-');a[2].set_title('half an orbit later (hours)');fig.tight_layout();fig.savefig('/tmp/q4.png',dpi=45)
