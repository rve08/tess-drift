import sys;sys.path.insert(0,'code')
import numpy as np,pickle
from scipy.optimize import least_squares
PA,TA,sA,PB,TB,sB=np.load('out/t933.npy')
O=pickle.load(open('out/t933c.pkl','rb'));D={s:(v[0],v[1],{6:1800,32:600,33:600,87:200}[s]/86400) for s,v in O.items()}
for s in(98,107):
    d=np.load(f'lc4/93373156_{s}.npz');t,f=d['t'],d['f'].astype(float);g=np.isfinite(f)&np.isfinite(t);D[s]=(t[g],f[g]/np.median(f[g]),120/86400)
def sh(x,w,q):   # smooth trapezoid-like dip, half length w, edge steepness q
    return np.where(abs(x)<w,(1-abs(x/w)**q),0.)
def mod(t,p,ex):
    c,d,w,q=p[:4];o=np.linspace(-.5,.5,7)[:,None]*ex;return d*sh(t[None]-c+o,w,q).mean(0)
import warnings;warnings.filterwarnings('ignore')
def one(t,f,ex,c,w,q,dep,free):
    k=abs(t-c)<w*2.6
    if k.sum()<12 or (abs(t[k]-c)<w).sum()<4 or not((t[k]<c-w*.3).any() and (t[k]>c+w*.3).any()):return None
    x,y=t[k],f[k];T0=c
    def r(p):
        m=mod(x,[T0+p[0]/24,p[1],w if not free else p[2],q if not free else p[3]],ex);A=np.c_[np.ones(len(x)),x-T0];b=np.linalg.lstsq(A,y+m,rcond=None)[0];return y+m-A@b
    p0=[0,dep]+([w,q] if free else []);b=None
    for s0 in(-.6,0,.6):
        z=least_squares(r,[s0]+p0[1:],x_scale=[.05,.01]+([.01,1] if free else []))
        if b is None or z.cost<b.cost:b=z
    sg=1.4826*np.median(abs(b.fun));C=np.linalg.pinv(b.jac.T@b.jac)*sg**2;return T0+b.x[0]/24,np.sqrt(C[0,0])/24,b.x[1],np.sqrt(C[1,1]),b.x,sg
h=lambda t,P,T0:(((t-T0)/P+.5)%1-.5)*P
def run(P,T,oth,w,q,dep,name):
    R=[]
    for s in sorted(D):
        t,f,ex=D[s]
        for n in range(int((t[0]-T)/P)-1,int((t[-1]-T)/P)+2):
            c=T+n*P
            if any(abs(h(c,a,b))<.27 for a,b in oth):continue
            z=one(t,f,ex,c,w,q,dep,False)
            if z and z[2]>3*z[3] and abs(z[0]-c)<.15:R.append((s,n,z[0],z[1],100*z[2],100*z[3]))
    return np.array(R)
A2=(PA,TA+sA*PA);B2=(PB,TB+sB*PB)
# shapes from sector 98/107 eclipses, free fit medians
def shape(P,T,oth,w,dep):
    L=[]
    for s in(98,107):
        t,f,ex=D[s]
        for n in range(int((t[0]-T)/P)-1,int((t[-1]-T)/P)+2):
            c=T+n*P
            if any(abs(h(c,a,b))<.27 for a,b in oth):continue
            z=one(t,f,ex,c,w,2.,dep,True)
            if z:L.append(z[4])
    L=np.array(L);return np.median(L[:,2]),np.median(L[:,3]),np.median(L[:,1])
res={}
for name,P,T,oth,dep in(('A main',PA,TA,[(PB,TB),B2],.1),('B main',PB,TB,[(PA,TA),A2],.085),('A second',*A2,[(PB,TB),B2],.013),('B second',*B2,[(PA,TA),A2],.012)):
    w,q,d=shape(P,T,oth,.08,dep) if 'main' in name else res[name[0]+' main'][1:4];
    if 'main' in name:res[name]=(None,w,q,d)
    R=run(P,T,oth,w,q,dep,name);res[name]=(R,w,q,d)
    ss=[]
    e=np.hypot(R[:,3],20/86400);p=np.polyfit(R[:,1],R[:,2],1,w=1/e);r=(R[:,2]-np.polyval(p,R[:,1]))*86400;chi=((r/e/86400)**2).sum()
    print(name,'half length %.2f h shape %.1f depth %.1f%% | n %d P %.6f T0 %.4f chi2 line %.1f'%(w*24,q,100*d,len(R),p[0],p[1],chi))
    p2=np.polyfit(R[:,1],R[:,2],2,w=1/e);print('   chi2 with bend %.1f'%((((R[:,2]-np.polyval(p2,R[:,1]))/e)**2).sum()))
    for s in sorted(set(R[:,0])):
        k=R[:,0]==s;ww=1/e[k]**2;print('   s%d n %d late %+.0f +- %.0f s, depth %.2f +- %.2f%%'%(s,k.sum(),(r[k]*ww).sum()/ww.sum(),ww.sum()**-.5*86400,np.average(R[k,4],weights=1/R[k,5]**2),(1/R[k,5]**2).sum()**-.5))
pickle.dump(res,open('out/t933t.pkl','wb'))
