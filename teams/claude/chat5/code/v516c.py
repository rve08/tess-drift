# V516 Cam: which e sin w do the shapes of the two eclipses allow? Two discs, all light curves shifted to one common gap
import sys;sys.path.insert(0,'code')
from v516b import *
from tiltfit import blocked,kep
tp=np.load('out/v516_tpl.npz');TP={'p':(tp['pc'],tp['pg']),'s':(tp['sc'],tp['sg'])}
def data(ty,binmin=3.):
    m=measure(ty,TP[ty],2);tr=np.polyfit((m[:,1]-2700)/365.25,m[:,2],1);X,Y=[],[]
    for s,t,y,c in R:
        x,v,n=seg(t,y,ty)
        for e in np.unique(n):
            k=n==e;tm=T0+(e+C0[ty])*P;D=np.polyval(tr,(tm-2700)/365.25)/3600;o=k&(np.abs(x-D)>HW[ty]*P*24*1.05)
            if (k&(np.abs(x)<HW[ty]*P*24)).sum()<90 or (o&(x<0)).sum()<25 or (o&(x>0)).sum()<25:continue
            q=np.polyfit(x[o],v[o],2);X.append(x[k]-D);Y.append(1-v[k]/np.polyval(q,x[k]))
    x,z=np.concatenate(X),np.concatenate(Y);b=np.arange(-3.6,3.6+1e-6,binmin/60);i=np.digitize(x,b);xx,yy,ee=[],[],[]
    for j in range(1,len(b)):
        v=z[i==j]
        if len(v)<8:continue
        md=np.median(v);sd=1.4826*np.median(np.abs(v-md));g=np.abs(v-md)<5*sd;xx.append(x[i==j][g].mean());yy.append(v[g].mean());ee.append(sd/np.sqrt(g.sum()))
    return np.array(xx)/24,np.array(yy),np.array(ee)
DD={ty:data(ty) for ty in 'ps'}
def Mconj(nu,e):E0=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2));return E0-e*np.sin(E0)
def ecos(h,dphi):
    lo,hi=-.6,.6
    for _ in range(50):
        c=(lo+hi)/2;e=np.hypot(c,h);w=np.arctan2(h,c);g=((Mconj(-np.pi/2-w,e)-Mconj(np.pi/2-w,e))/2/np.pi)%1
        if g<dphi:lo=c
        else:hi=c
    return c
def model(q,h,ld=(None,None)):
    r1,k,J,u1,u2,f3,ci,dp,ds,gs=q;o={}
    for ty in 'ps':
        x=DD[ty][0]-(dp if ty=='p' else ds)/86400;ec=ecos(h,(.6225+gs)%1);e=np.hypot(ec,h);w=np.arctan2(h,ec);f1=(1-f3)/(1+J*k*k*(1-u2/3)/(1-u1/3));f2=1-f3-f1;si=np.sqrt(1-ci*ci);nu0=(np.pi/2-w) if ty=='p' else (-np.pi/2-w);M0=Mconj(nu0,e);E=kep(M0+2*np.pi*x/P,e);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));d=(1-e*np.cos(E))*np.sqrt(np.maximum(1-(si*np.sin(nu+w))**2,0));o[ty]=f1*blocked(d/r1,k,u1,0.) if ty=='p' else f2*blocked(d/(r1*k),1/k,u2,0.)
    return o
FL={'p':2.5e-4,'s':6e-5}
def res(q,h):m=model(q,h);return np.concatenate([(DD[t][1]-m[t])/np.hypot(DD[t][2],FL[t]) for t in 'ps']+[[(q[3]-.45)/.15,(q[4]-.55)/.15]])
LO=np.array([.02,.1,.0,.1,.1,0.,0.,-900,-900,-.0]);HI=np.array([.35,3.,3.,.8,.9,.9,.4,900,900,.0001])
def fit(h,starts):
    b=None
    for q0 in starts:
        try:r=least_squares(res,np.clip(q0,LO+1e-6,HI-1e-6),args=(h,),bounds=(LO,HI),x_scale=[.01,.05,.05,.1,.1,.1,.02,20,20,1e-4],max_nfev=60)
        except Exception as x:continue
        if b is None or r.cost<b.cost:b=r
    return b
if __name__=='__main__':
    print('points',{t:len(DD[t][0]) for t in DD},'largest depth',DD['p'][1].max(),DD['s'][1].max());rng=np.random.default_rng(1);out={}
    S=[[r1,k,J,.45,.55,f,ci,0,0,0] for r1 in(.1,.16) for k in(.5,.9) for ci in(.08,.16) for f,J in((.05,.1),(.35,.1))]
    for h in(-.15,-.1,-.05,-.02,0,.02,.05,.08,.1,.12,.15,.2,.25):
        b=fit(h,S if not out else [out[max(out)].x]+S[::3]);out[h]=b;q=b.x;m=model(q,h);print('e sin w %+.2f: chi2 %.0f (main %.0f of %d, second %.0f of %d) | r1 %.3f r2 %.3f J %.3f f3 %.2f tilt %.2f e %.3f u %.2f %.2f'%(h,2*b.cost,(((DD['p'][1]-m['p'])/np.hypot(DD['p'][2],FL['p']))**2).sum(),len(DD['p'][0]),(((DD['s'][1]-m['s'])/np.hypot(DD['s'][2],FL['s']))**2).sum(),len(DD['s'][0]),q[0],q[0]*q[1],q[2],q[5],np.degrees(np.arccos(q[6])),np.hypot(h,ecos(h,.6225)),q[3],q[4]),flush=True)
    import pickle;pickle.dump({h:(2*b.cost,b.x) for h,b in out.items()},open('out/v516_shape.pkl','wb'))
