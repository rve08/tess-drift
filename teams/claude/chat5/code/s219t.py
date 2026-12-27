import sys;sys.path.insert(0,'code')
import numpy as np,pickle
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
from quad1 import pr
L=[]
for s in(24,25,50,51,77,78):
    d=np.load(f'ffi/219469945_spoc_{s}.npz');t,f=d['t'],d['f']/np.nanmedian(d['f']);L.append((s,t,f,np.median(np.diff(t))))
PA,TA=2.7176,1959.7065;hA=.17;hB=.27
Bm=[1957.7,1972.65,1987.6,2002.6,2676.6,2691.5,3440.4];Bs=[1965.35,1980.35,1995.4,2683.85,2698.8,2713.7,3417.35,3447.35]
def near(x,C):return min(abs(x-c) for c in C)
def A_(k):return TA+PA*np.arange(-3,560)+(0 if k==0 else 1.36)
def fit(t,f,ex,c,h,shape=None,deg=2,other=[]):
    k=(abs(t-c)<h*2.6)
    for o,ho in other:k&=(abs(t-o)>ho)|(abs(t-c)<0)
    x,z=t[k]-c,f[k]
    if (abs(x)<h).sum()<max(3,.65*2*h/ex) or (x<-h).sum()<2 or (x>h).sum()<2:return None
    B=np.stack([x**j for j in range(deg+1)],1);b=None
    def r(v):w,q=(v[2],v[3]) if shape is None else shape;m=v[1]*pr(x,v[0],w,q,ex);a=np.linalg.lstsq(B,z+m,rcond=None)[0];return z+m-B@a
    for s0 in(-.05,0,.05):
        y=least_squares(r,[s0,.03]+([h*.8,2.] if shape is None else []),bounds=([-h*.7,-.02]+([h*.35,.8] if shape is None else []),[h*.7,.4]+([h*1.3,15] if shape is None else [])),x_scale=[.01,.01]+([.02,1] if shape is None else []))
        if b is None or y.cost<b.cost:b=y
    sg=np.sqrt(2*b.cost/max(len(x)-deg-len(b.x)-1,1));C=np.linalg.pinv(b.jac.T@b.jac)*sg**2;return c+b.x[0],np.sqrt(C[0,0]),b.x[1],np.sqrt(C[1,1]),*(b.x[2:] if shape is None else shape)
E={'A1':[],'A2':[],'B1':[],'B2':[]}
off=0.
def allA(shape):
    for kk in(0,1):
        R=[]
        for s,t,f,ex in L:
            for c in A_(kk):
                if not(t[0]<c<t[-1]):continue
                # rough place first
                i=abs(t-c)<.35
                if i.sum()<8:continue
                g=np.convolve(f[i],np.ones(3)/3,'same');c0=t[i][1:-1][np.argmin(g[1:-1])]
                if abs(c0-c)>.2:c0=c
                if near(c0,Bm+Bs)<.55:continue
                z=fit(t,f,ex,c0,hA,shape[kk] if shape else None)
                if z:R.append((s,round((c-A_(kk)[3])/PA),*z))
        E['A%d'%(kk+1)]=np.array(R)
allA(None);sh=[(np.median(E[k][:,6]),np.median(E[k][:,7])) for k in('A1','A2')];print('shapes A',sh);allA(sh)
# take A out, then B
for i,(s,t,f,ex) in enumerate(L):
    m=np.zeros(len(t))
    for kk,k in enumerate(('A1','A2')):
        e=E[k];p=np.polyfit(e[:,1],e[:,2],1);dep=np.median(e[e[:,0]==s,4]) if (e[:,0]==s).any() else np.median(e[:,4]);loc=np.median(e[e[:,0]==s,2]-np.polyval(p,e[e[:,0]==s,1])) if (e[:,0]==s).any() else 0
        for n in range(-5,560):m+=dep*pr(t,np.polyval(p,n)+loc,*sh[kk],ex) if t[0]-1<np.polyval(p,n)<t[-1]+1 else 0
    L[i]=(s,t,f+m,ex)
for k,C in(('B1',Bm),('B2',Bs)):
    R=[]
    for s,t,f,ex in L:
        for c in C:
            if t[0]<c<t[-1]:
                z=fit(t,f,ex,c,hB,None,2)
                if z:R.append((s,c,*z))
                else:print('no fit',k,s,c)
    E[k]=np.array(R);print(k);[print('  s%d %.4f +- %.4f depth %.2f+-%.2f%% half %.3f shape %.1f'%(r[0],r[2],r[3],100*r[4],100*r[5],r[6],r[7])) for r in R]
for k in('A1','A2'):
    e=E[k];p=np.polyfit(e[:,1],e[:,2],1);r=(e[:,2]-np.polyval(p,e[:,1]))*86400;print(k,'P %.6f T0 %.4f n %d'%(*p,len(e)));[print('   s%d %.1f  %+.0f +- %.0f s (n %d) depth %.2f%%'%(s,e[e[:,0]==s,2].mean(),np.median(r[e[:,0]==s]),1.48*np.median(abs(r[e[:,0]==s]-np.median(r[e[:,0]==s])))/np.sqrt((e[:,0]==s).sum()),(e[:,0]==s).sum(),100*np.median(e[e[:,0]==s,4]))) for s in(24,25,50,51,77,78) if (e[:,0]==s).any()]
pickle.dump(E,open('out/s219_times.pkl','wb'))
