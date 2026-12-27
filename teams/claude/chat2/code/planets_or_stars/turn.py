"""own turning of each pair from the lap difference of main and second eclipse, set against the paper's"""
from prep import *
from scipy.optimize import brentq
PT="""123951716 3.84 .01|81741369 .85 .01|293225466 13.3 .7|457579488 .48 .02|158330804 .61 .03|286310830 1.12 .07|274182408 1.9 .1|292357653 .507 .009|124282654 2.9 .3|51629874 14.7 1.4|396170777 1.3 .1|56023695 27.3 2.7|253270207 5.1 .5|82893635 .76 .07|146204045 7.2 .8|283651681 1.1 .1|61656788 1.79 .03|444544588 24.3 3.1|139699256 1.3 .1|252497283 2.7 .3|196989952 2.57 .03|167699456 4.0 .6|343127696 22.2 3.5|115396972 64 17|399127035 8.8 2.4|355503224 .8 .1|95622298 5.9 1.6|64366964 11.5 .7|291751499 16.2 5.2|198242678 65 22|84546771 42 14|167756615 15.8 5.8|441496809 4.8 1.9|165615442 13 6|121092916 7.0 4.3|342356517 1.9 1.4"""
PT={r.split()[0]:(float(r.split()[1]),float(r.split()[2])) for r in PT.split('|')}
def gap(e,w):
    """share of the lap from main (star 2 in front, w+v=90) to second eclipse"""
    M=[]
    for th in(np.pi/2-w,-np.pi/2-w):
        E=2*np.arctan2(np.sqrt(1-e)*np.sin(th/2),np.sqrt(1+e)*np.cos(th/2));M.append(E-e*np.sin(E))
    return ((M[1]-M[0])/tau)%1
def solve(f,es):
    """e cos w that gives this gap with this e sin w"""
    m=np.sqrt(max(0,.94**2-es*es));c=np.linspace(-m,m,161);e=np.hypot(c,es);w=np.arctan2(es,c);v=((gap(e,w)-f+.5)%1)-.5
    k=np.where((v[1:]*v[:-1]<=0)&(abs(v[1:]-v[:-1])<.2))[0]
    if not len(k): return np.nan
    k=k[0];lo,hi=c[k],c[k+1];s0=v[k]
    for _ in range(40):
        q=.5*(lo+hi);x=((gap(np.hypot(q,es),np.arctan2(es,q))-f+.5)%1)-.5
        if x*s0>0: lo=q
        else: hi=q
    return .5*(lo+hi)
def own(tic):
    R=clock(tic);t,y,e,k,s,c=R;o=EC[tic];P=o['P'];fl,_=cnoise(R)
    T=[x for x in o['times'] if x['e']<.01 and x['d']>0];dm=[np.median([x['d'] for x in T if x['k']==q] or [0]) for q in(0,1)];T=[x for x in T if .5*dm[x['k']]<x['d']<1.6*dm[x['k']]]
    c=np.array([x['c'] for x in T],float);t=np.array([x['t'] for x in T]);e=np.array([x['e'] for x in T])*86400;kd=np.array([x['k'] for x in T]);s=np.array([x['s'] for x in T]);u=np.unique(s)
    # one common jump per sector (clock waves, clock errors) + start of each kind + drift of the second against the main eclipse
    both=sum(1 for a in u if ((s==a)&(kd==0)).any() and ((s==a)&(kd==1)).any())
    X=np.c_[np.array([(s==a)*1. for a in u]).T,(kd==1)*1.,(kd==1)*(c-c.mean())] if both>=2 else np.c_[(kd==0)*1.,c-c.mean(),(kd==1)*1.,(kd==1)*(c-c.mean())];y=(t-P*(c-c.mean()));y=(y-np.where(kd==1,y[kd==1].mean() if (kd==1).any() else 0,y[kd==0].mean()))*86400
    m=np.ones(len(t),bool);sg=5.
    for _ in range(8):
        w=1/np.hypot(e,sg);q=np.linalg.lstsq(X[m]*w[m,None],y[m]*w[m],rcond=None)[0];r=y-X@q;m=abs(r)*w<6;dof=m.sum()-np.linalg.matrix_rank(X[m]);rob=np.sum((r[m]*w[m])**2)/max(1,dof);sg=np.clip(sg*np.sqrt(rob),3,2000)
    C=np.linalg.pinv((X[m]*w[m,None]).T@(X[m]*w[m,None]));
    both=sum(1 for a in u if ((s==a)&(kd==0)).any() and ((s==a)&(kd==1)).any())
    return q[-1],np.sqrt(C[-1,-1]),sg,int(m.sum()),both,u.tolist(),np.ptp(c)
if __name__=='__main__':
    O={}
    for k in TAB:
        o=EC[k];_,_,_,es=shape(k);f=(o['p'][1]-o['p'][0])%1;q=np.hypot
        try: ec=solve(f,es);e=np.hypot(ec,es);w=np.arctan2(es,ec);dw=1e-4;dfdw=(gap(e,w+dw)-gap(e,w-dw))/(2*dw)
        except Exception as x: ec=e=dfdw=np.nan;w=0
        a,ea,sg,n,both,u,N=own(k);pp=dfdw*o['P']*86400*np.radians(PT[k][0]*1e-3);per=np.degrees(1/(dfdw*o['P']*86400))*1e3
        O[k]=dict(ecosw=float(ec),esinw=float(es),drift=float(a),edrift=float(ea),pred=float(pp),turn=float(a*per),eturn=float(abs(ea*per)),paper=PT[k],both=both,sect=u,sg=float(sg),n=n)
        print(f"{k} P {o['P']:.2f} ecosw {ec:+.4f} esinw {es:+.3f} | drift {a:+.3f} +- {ea:.3f} s/lap, paper's turning asks {pp:+.3f} | own turning {a*per:.2f} +- {abs(ea*per):.2f}, paper {PT[k][0]} +- {PT[k][1]} | sectors with both {both} of {u} scatter {sg:.0f} n {n}")
    json.dump(O,open(D+'turn.json','w'))
