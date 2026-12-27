
import sys,csv,json,os,numpy as np,warnings;warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/claude/rv/et');sys.path.insert(0,'/home/claude/rv');import posfit,third as T3
from scipy.optimize import least_squares
E='/home/claude/rv/we/ep/';RR={r['tic']:r for r in csv.DictReader(open('/home/claude/rv/le/long_eclipses.csv'))};Z0=2457936.875-2457000
GA=json.load(open('/home/claude/rv/we/gaia.json'));SR={x['source_id']:x for x in GA['src']}
f_=lambda x,k:float(x[k]) if x.get(k) not in(None,'','NaN') else np.nan
def kf(t,P,e,tp):
    M=np.remainder(2*np.pi*(t-tp)/P+np.pi,2*np.pi)-np.pi;x=M+e*np.sin(M)
    for _ in range(30): x=x-(x-e*np.sin(x)-M)/(1-e*np.cos(x))
    return 2*np.arctan2(np.sqrt(1+e)*np.sin(x/2),np.sqrt(1-e)*np.cos(x/2)),x
def tc(P,e,w,tp,side):   # side +1: star 1 behind (it is eclipsed); -1: star 1 in front
    f=side*np.pi/2-w;x=2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(f/2));return tp+(x-e*np.sin(x))*P/2/np.pi
def data(tic):
    g=RR[tic]['gaia_dr4'];D=dict(g=g,tic=tic)
    f=E+g+'_EPOCH_PARAMETERS_RVS_SINGLE.csv'
    D['rv']=np.array(T3.rv(f)) if os.path.exists(f) else np.zeros((3,0))
    V=posfit.load(E+g+'_EPOCH_ASTROMETRY.csv');D['as']=np.array([a[:5] for a in V],float).T
    return D
def rvm(t,P,e,w,tp): f,_=kf(t,P,e,tp);return np.cos(f+w)+e*np.cos(w)
def asd(t,psi,pf,P,e,tp):   # columns: place, parallax, motion, four orbit numbers (A B F G)
    _,x=kf(t,P,e,tp);X,Y=np.cos(x)-e,np.sqrt(1-e*e)*np.sin(x);s,c=np.sin(psi),np.cos(psi);y=(t-Z0)/365.25;return np.array([s,c,pf,y*s,y*c,X*c,X*s,Y*c,Y*s]).T
def ti(A,B,F,G):
    u=(A*A+B*B+F*F+G*G)/2;v=A*G-B*F;a=np.sqrt(u+np.sqrt(max(u*u-v*v,0)));i=np.degrees(np.arccos(np.clip(v/a/a,-1,1)));p=np.arctan2(B-F,A+G);q=np.arctan2(-B-F,A-G);return a,i,np.degrees((p+q)/2)%360,np.degrees((p-q)/2)%360
def rvscan(D,Ps,ef=2.):
    t,v,s=D['rv'];w=1/np.hypot(s,ef);O=[]
    for P in Ps:
        for e in(0,.3,.6):
            for tp in(np.arange(8 if e else 1)/8*P):
                f,_=kf(t,P,e,tp);X=np.c_[np.ones(len(t)),np.cos(f),np.sin(f)];q=np.linalg.lstsq(X*w[:,None],v*w,rcond=None)[0];O.append((np.sum(((v-X@q)*w)**2),P,e,tp,np.hypot(q[1],q[2])))
    return sorted(O)
