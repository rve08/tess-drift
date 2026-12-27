import sys;sys.path.insert(0,'/home/claude/rv/et');from s557 import *;from astropy.wcs import WCS;import warnings;warnings.filterwarnings('ignore')
from scipy.optimize import least_squares
L=load();P=7.61169;T0=4.4750
D=[];
for l in L:
    t=l['t'];fl=lambda tb:(abs(((tb-T0)/(P/2)+.5)%1-.5)*(P/2)<.16)
    m,tb,yb,o=smooth(t,l['y'],mask=fl);mx=smooth(t,l['x'],mask=fl)[0];mz=smooth(t,l['z'],mask=fl)[0]
    # how strongly does the centroid follow a real shift of the star? regress on pointing (raw centroid against POS_CORR)
    l.update(r=l['y']/m-1,dx=l['x']-mx,dz=l['z']-mz)
D=L
def fold(P,T0,half):
    ph=np.concatenate([((l['t']-T0)/P-half+.5)%1-.5 for l in L])*P*24;r=np.concatenate([l['r'] for l in L]);return ph,r
for half,n in((0,'main'),(.5,'second')):
    ph,r=fold(P,T0,half);b=np.arange(-5,5.01,.5);print(n,'profile (ppm per half hour):',[int(np.median(r[(ph>=a)&(ph<a+.5)])*1e6) for a in b[:-1]])
# trapezoid fit for clock and shape, both dips
def trap(x,d,w,ing): return -d*np.clip((w/2-abs(x))/ing,0,1)
def tm(half,sel):
    x=np.concatenate([(((L[i]['t']-T0)/P-half+.5)%1-.5)*P for i in sel]);r=np.concatenate([L[i]['r'] for i in sel]);k=(abs(x)<.35)&(abs(r)<.006);x,r=x[k],r[k];b=np.floor(x*144).astype(int);u,ii=np.unique(b,return_inverse=True);n=np.bincount(ii);xb=np.bincount(ii,x)/n;yb=np.bincount(ii,r)/n;e=np.std(r)/np.sqrt(n)
    return min((least_squares(lambda p:(trap(xb-p[3],p[0],p[1],p[2])+p[4]-yb)/e,[.0025,w0,.06,s0,0],x_scale=[1e-3,.03,.02,.02,1e-4],bounds=([0,.05,.005,-.2,-.01],[.02,.6,.3,.2,.01])) for w0 in(.15,.25) for s0 in(-.03,.03)),key=lambda q:q.cost)
al=range(len(L));G=[[i for i in al if L[i]['s']<50],[i for i in al if 50<L[i]['s']<80],[i for i in al if L[i]['s']>80]]
for half,n in((0,'main'),(.5,'second')):
    for g,lab in((al,'all'),(G[0],'2020-21'),(G[1],'2023'),(G[2],'2024-25')):
        q=tm(half,g);J=np.linalg.inv(q.jac.T@q.jac);print(n,lab,'depth %.0f +- %.0f ppm, width %.2f h, ingress %.2f h, shift %.1f +- %.1f min'%(q.x[0]*1e6,J[0,0]**.5*1e6,q.x[1]*24,q.x[2]*24,q.x[3]*1440,J[3,3]**.5*1440))
# light centre
ra0,de0=74.904417725,-60.95408776
def pos(half,T0=T0,quiet=False):
    O=[]
    for l in L:
        x=(((l['t']-T0)/P-half+.5)%1-.5)*P;i=abs(x)<.05;o=(abs(x)>.13)&(abs(x)<.35);good=(abs(l['r'])<.01)&(abs(l['dx'])<.01)&(abs(l['dz'])<.01)
        if (i&good).sum()<60: continue
        f=lambda v:v[i&good].mean()-v[o&good].mean();d=-f(l['r']);a,b=f(l['dx']),f(l['dz']);se=l['r'][o&good].std()/np.sqrt((i&good).sum())
        rx,rz=-a/d,-b/d       # dip source minus light centre, pixels
        O.append((l['s'],d,rx,rz,a,b))
    return np.array(O)
def sky(O):
    R=[]
    for q in O:
        l=[k for k in L if k['s']==q[0]][0];h=l['ap'];M=np.array([[h['PC1_1']*h['CDELT1'],h['PC1_2']*h['CDELT1']],[h['PC2_1']*h['CDELT2'],h['PC2_2']*h['CDELT2']]])*3600;v=M@q[2:4];R.append((v[0],v[1],q[1]))
    return np.array(R)
nb=np.array([(74.904101372-ra0)*np.cos(np.radians(de0))*3600,(-60.95521966-de0)*3600]);print('neighbour is at %.2f E %.2f N arcsec from the bright star; light share in G %.3f, RP %.3f'%(*nb,10**(-.4*(13.179-9.739)),10**(-.4*(12.301-9.678))))
if __name__=='__main__':
    for half,n in((0,'main dip'),(.5,'second dip')):
        O=pos(half);R=sky(O);w=R[:,2]**2;w=np.where(R[:,2]>0,w,0);m=np.average(R[:,:2],0,weights=w);rng=np.random.default_rng(0);bs=np.array([np.average(R[j,:2],0,weights=w[j]+1e-15) for j in rng.integers(0,len(R),(1000,len(R)))]);md=np.median(R[:,:2],0)
        print(n,len(R),'sectors; dip source minus light centre: %.2f +- %.2f E, %.2f +- %.2f N arcsec (median %.2f %.2f)'%(m[0],bs[:,0].std(),m[1],bs[:,1].std(),*md))
        for lab,g in(('2020-21',R[O[:,0]<50]),('2023',R[(O[:,0]>50)&(O[:,0]<80)]),('2024-25',R[O[:,0]>80])): 
            if len(g): print('    ',lab,np.average(g[:,:2],0,weights=g[:,2]**2).round(2))
    np.save('c557_pos.npy',sky(pos(0)))
