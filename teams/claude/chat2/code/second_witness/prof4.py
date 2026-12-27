import sys;sys.path.insert(0,'/home/claude/rv/w2')
from runfour import *
from scipy.optimize import brentq
def m4(f,Mi): return brentq(lambda m:m**3/(Mi+m)**2-f,1e-6,1e6)
def E4(t,P,e,M_):
    a=tau*(t-2600)/P+M_;E=a+e*np.sin(a)
    for _ in range(30): E-=(E-e*np.sin(E)-a)/(1-e*np.cos(E))
    return E
def rows(q3,q4,D,rv,Pin,se,sr):
    t,y,e,fl=D;tv,v,ev=rv;w=1/np.hypot(e,se);wv=1/np.hypot(ev,sr);x=(t-2600)/1000;Bv=rvbase(tv,Pin,False);U=Vs(t,*[np.array([q]) for q in(np.exp(q3[0]),q3[1],q3[2],q3[3])])[0]
    C=[np.ones(len(t)),x]+([fl] if fl.any() else [])+[U];Z=[0*tv]*len(C)
    if q4 is not None:
        P,e4,M_=np.exp(q4[0]),q4[1],q4[2];E=E4(t,P,e4,M_);Ev=E4(tv,P,e4,M_);k=299792.458*tau/P/86400/(1-e4*np.cos(Ev));C+=[np.cos(E)-e4,np.sin(E)];Z+=[-k*np.sin(Ev),k*np.cos(Ev)]
    nc=len(C);C+=[0*t]*(Bv.shape[1]+1);Z+=[*Bv.T,Vr(tv,np.exp(q3[0]),*q3[1:4])];return np.vstack([np.stack(C,1)*w[:,None],np.stack(Z,1)*wv[:,None]]),np.r_[y*w,v*wv],nc
def solve1(q3,q4,*a):
    X,z,nc=rows(q3,q4,*a);sc=np.linalg.norm(X,axis=0);sc[sc==0]=1;c=np.linalg.lstsq(X/sc,z,rcond=1e-9)[0]/sc;return z-X@c,c,nc
def physical(P,e4,c,nc):
    """size of the path (au, along the line of sight) and mass function"""
    a=np.hypot(c[nc-2],c[nc-1]/np.sqrt(1-e4**2))*299792.458/1.495979e8;return a,a**3/(P/365.25)**2
if __name__=='__main__':
    Pin=s['P'];J=json.load(open(W2+'four.json'))
    for nm,D in(('all',D_),('no99',D_[:,~bad])):
        se,sr=J[nm]['se'],J[nm]['sr'];q0=np.array(J[nm]['fits']['b']['p'][:4]);A=(D,rv,Pin,se,sr);out=[];print(nm,'se %.0f sr %.2f'%(se,sr))
        for P4 in(2500,3000,3500,4000,5000,6000,7000,8000,9000,10000,11000,12000,13000,14000,16000,18000,20000,25000,30000,40000,60000):
            g_=[]
            for e4 in(0.,.15,.3,.45,.6,.75):
                for M_ in(np.arange(24)/24*tau if e4>0 else [0.]):
                    r=solve1(q0,(np.log(P4),e4,M_),*A)[0];g_.append((r@r,e4,M_))
            best={}
            for round_ in(True,False):
                x=sorted([q for q in g_ if (q[1]==0)==round_])[:3];b=None
                for c0,e4,M_ in x:
                    f=(lambda p:solve1(p[:4],(np.log(P4),0.,0.),*A)[0]) if round_ else (lambda p:solve1(p[:4],(np.log(P4),p[4],p[5]),*A)[0]);st=[*q0]+([] if round_ else [e4,M_]);r=least_squares(f,st,bounds=([6.5,0,-30,-30]+([] if round_ else [0,-9]),[7.6,.93,30,30]+([] if round_ else [.85,16])),x_scale=[.01,.05,.2,.2]+([] if round_ else [.1,.2]))
                    if b is None or r.cost<b[0]: b=(r.cost,r.x)
                p=b[1];e4=0. if round_ else p[4];_,c,nc=solve1(p[:4],(np.log(P4),e4,0. if round_ else p[5]),*A);a,f_=physical(P4,e4,c,nc);best[round_]=(2*b[0],e4,a,f_,m4(f_,3.3))
            out.append((P4,best[True],best[False]));print('lap4 %6d d = %5.1f yr | round chi2 %8.1f path %.1f au f %.3g m4>= %.2f | stretched chi2 %8.1f e %.2f path %.1f au f %.3g m4>= %.2f'%(P4,P4/365.25,best[True][0],*best[True][2:],best[False][0],best[False][1],*best[False][2:]),flush=True)
        json.dump(out,open(W2+f'prof4_{nm}.json','w'),default=float)
    # speed trend again with the measured errors
    sets=[tuple(np.array(x) for x in q) for q in S_];o=solve(sets,rv,Pin,q0,sc=1.);bs=fake(sets,rv,Pin,o);print('trend %.2f +- %.2f (boot %.2f), bend %.0f expected %.2f, scatter %.2f'%(o['trend'],o['strend'],bs,o['c2'],.0069399*o['c2'],o['sr']))
