from v339_events import *
import contextlib,io
from scipy.stats import spearmanr
def profile(mode,t,v,train,p):
    def gaussian(t,c,w,d):
        return d*np.exp(-4*np.log(2)*((t-c)/w)**2)
    if mode.startswith('fourier'):
        a=t[:,None]*2*np.pi*np.arange(1,int(mode[7:])+1)/period
        m=np.c_[np.ones(len(t)),np.cos(a),np.sin(a)]
        return m@np.linalg.lstsq(m[train],v[train],rcond=None)[0],[]
    ini=[0,p[2],p[3],p[4]];lo=[-2,3,.2,.2];hi=[2,10,5,.55]
    if mode in ('asym','twoAsym'):
        ini+=[1.4];lo+=[.2];hi+=[5]
    if mode=='tail':
        ini+=[.1,70];lo+=[0,3];hi+=[.35,300]
    if mode.startswith(('one','two')):
        ini+=[81,21,.2];lo+=[30,5,0];hi+=[100,90,.5]
    if mode.startswith('two'):
        ini+=[43,16,.12];lo+=[20,3,0];hi+=[55,45,.4]
    def predict(q):
        out=shape(t,q,'asym' if mode in ('asym','twoAsym') else ('gauss' if mode in ('gauss','twoCloud') else 'edge'))
        if mode=='tail':
            z=(t-3)%period
            out+=q[4]*np.exp(-z/q[5])
        if mode.startswith(('one','two')):out+=gaussian(t,*q[-3:]) if mode=='one' else gaussian(t,*q[-6:-3])+gaussian(t,*q[-3:])
        return out
    a=least_squares(lambda q:(predict(q)-v)[train],ini,bounds=(lo,hi),loss='soft_l1',f_scale=.03)
    assert a.success
    return predict(a.x),a.x
N=[];Z=[];V=[]
for n in range(-9,10):
    t,v=agg(opt&(k==n),n)
    N.extend([n]*len(t));Z.extend(t);V.extend(v)
N,Z,V=map(np.array,[N,Z,V])
def validate():
    modes='fourier3 fourier10 gauss edge asym tail one twoCloud two twoAsym'.split()
    res={m:np.zeros(len(N)) for m in modes}
    for n in np.unique(N):
        train=N!=n
        with contextlib.redirect_stdout(io.StringIO()):
            q=timing(r,k,x,s,opt&(k!=n),y,L)
        t=Z+p[0]-q[0]+(p[1]-q[1])*N
        for m in modes:
            pred,_=profile(m,t,V,train,q)
            res[m][~train]=pred[~train]-V[~train]
    print('n',len(N),sum(abs(Z)<10))
    for m in modes:
        pred,coef=profile(m,Z,V,np.ones(len(V),bool),p)
        print(m,np.round([100*np.sqrt(np.mean(res[m][i]**2)) for i in [N<100,abs(Z)<10,(Z>15)&(Z<110)]],3),'params',np.round(coef,3))
    for a,b,i in [('two','one',Z>15),('asym','edge',abs(Z)<10),('edge','gauss',abs(Z)<10),('two','tail',Z>15)]:
        print(a,'beats',b,sum(np.mean(res[a][i&(N==n)]**2)<np.mean(res[b][i&(N==n)]**2) for n in np.unique(N[i])),len(np.unique(N[i])))
    for j in [((Z>=38)&(Z<51)),((Z>=72)&(Z<91))]:
        for count in (1,3):
            ns=[n for n in np.unique(N[j]) if sum(j&(N==n))>=count]
            d=[np.median(V[j&(N==n)]) for n in ns]
            print('trend',count,len(ns),spearmanr(ns,d),np.round(d,3))
    for a,h in [(38,51),(72,91)]:
        differences=[]
        for n in np.unique(N):
            i=(N==n)&(Z>=a)&(Z<h);b=(N==n)&(Z>=54)&(Z<61)
            if i.any() and b.any():differences.append(np.median(V[i])-np.median(V[b]))
        print(a,len(differences),np.round(differences,3),np.median(differences))
    print('2020 high cadence')
    for t,v in zip(Z[(N==0)&(abs(Z)<10)],V[(N==0)&(abs(Z)<10)]):print(round(t,3),round(v,3))
    print('WISE core')
    for a in data():
        if a[1][0]=='W' and abs(a[0]-epoch)<4: print(a)
if __name__=='__main__':validate()
