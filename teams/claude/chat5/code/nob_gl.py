# blind test on Gaia's brightness per visit. Rule: RULE_laps_nobody_has_3.md
import sys;sys.path.insert(0,'code')
import nob_q as q,nob_o as o,gfold,numpy as np,pickle,json
def design(t,S,dA,dB,sl,Tm):
    """columns: level, four eclipse kinds. dA,dB: delay (s) of the main eclipse of each pair at times t"""
    C=[np.ones(len(t))]
    for k,d in ((0,dA),(1,dB)):
        P,T0=S['P'][k],S['T'][k]
        for j,(ph,w,qq) in enumerate(S['sh'][k]):
            off=0. if j==0 else (sl[k][0]+sl[k][1]*(t-Tm))/86400;C.append(-o.shape(o.fo(t,T0+d/86400+off+ph*P,P),w,qq,.0005))
    return np.array(C).T
class GL:
    def __init__(s,t):
        s.t=t;s.S=o.fit_(t);s.r=pickle.load(open(f'nob/orbg/{t}.pkl','rb'));s.R=s.r['R'];s.Tm=s.r['Tm'];g=gfold.rd(str(t));s.g=g[:,0];s.y=g[:,1]/np.median(g[:,1]);s.e0=g[:,2]/np.median(g[:,1]);s.sl=[o.slide(s.S,k) for k in(0,1)];N=o.nuis(s.R,s.Tm,s.r['sl']);s.N=N;s.w=1/s.R[:,3];s.out=None
        # nuisance columns at Gaia's dates for the main eclipses (order as in nuis)
        x=(s.g-s.Tm)/1000;s.cols=[]
        for k in(0,1):
            m=s.R[:,1]==k;sec=(m&(s.R[:,5]==1)).any();a=np.zeros((len(s.g),0));C=[np.ones(len(x)),x]+([np.zeros(len(x))] if sec else [])+([-.5*x] if sec and s.r['sl'][k] else []);s.cols.append(np.array(C).T)
        # visits near an eclipse of the steady clock are not used for the scatter
        D0=s.nui(np.zeros(len(s.R)));far=np.ones(len(x),bool)
        for k in(0,1):
            for ph,w,_ in s.S['sh'][k]:far&=abs(o.fo(s.g,s.S['T'][k]+D0[k]/86400+ph*s.S['P'][k],s.S['P'][k]))>w*1.7+.03
        s.far=far;z=s.y[far];s.sg=max(1.4826*np.median(abs(z-np.median(z))),np.median(s.e0));s.W=np.ones(len(x))/s.sg
    def nui(s,mod):
        """delays of both pairs at Gaia's dates from constant and drift fitted to the TESS+ASAS-SN times after taking the model away"""
        c=np.linalg.lstsq(s.N*s.w[:,None],(s.R[:,2]-mod)*s.w,rcond=None)[0];n=s.cols[0].shape[1];return s.cols[0]@c[:n],s.cols[1]@c[n:]
    def chi(s,dA,dB,full=False):
        A=design(s.g,s.S,dA,dB,s.sl,s.Tm)*s.W[:,None];y=s.y*s.W;from scipy.optimize import nnls;c,_=nnls(A,y);z=y-A@c
        if full:return z,c
        return np.minimum(z**2,1e9 if s.out is None else 1e9)[s.keep if hasattr(s,'keep') else slice(None)].sum()
    def orb(s,p):
        """formula orbit"""
        a,b=s.nui(o.curveg(p,s.R[:,0]-s.Tm,s.R[:,1],*s.S['P']));x=s.g-s.Tm;return a+o.curveg(p,x,np.zeros(len(x)),*s.S['P']),b+o.curveg(p,x,np.ones(len(x)),*s.S['P'])
    def four(s,v):
        """four-body orbit"""
        z=q.Q4(s.t);z.ta=min(z.ta,s.g.min()-20);z.tb=max(z.tb,s.g.max()+20);oo,T=z.oc(np.array(v),True);out=[]
        n=s.nui(oo)
        for k in(0,1):out.append(n[k]+np.interp(s.g,T[k][0],T[k][1]))
        return out
    def kof(s,P,e,tau,om,qa,lim=20.):
        """best size for a given shape (times of TESS and ASAS-SN)"""
        x=s.R[:,0]-s.Tm;L0=o.curveg((P,e,tau,om,0.,qa),x,s.R[:,1],*s.S['P']);L1=o.curveg((P,e,tau,om,1.,qa),x,s.R[:,1],*s.S['P'])-L0;Q=getattr(s,'Q_',None)
        if Q is None:s.Q_=Q=np.linalg.qr(s.N*s.w[:,None])[0]
        pr=lambda v:v*s.w-Q@(Q.T@(v*s.w));a,b=pr(L1),pr(s.R[:,2]-L0);K=np.clip((a@b)/(a@a),0,499.005*(lim*(P/365.25)**2)**(1/3));return K
