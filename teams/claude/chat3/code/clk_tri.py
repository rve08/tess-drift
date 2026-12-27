"""two clocks -> orbit; then Gaia positions (RULE_second_clock_masses.md); then all together"""
import sys,pickle,numpy as np;sys.path.insert(0,'/home/claude/work/gd')
from scipy.optimize import least_squares
from j102 import loadpos,C_AU_S
from po import kep
T2=2*np.pi;YR=365.25
class F:
    def __init__(s,t,sid,sign=-1,jo=0,jp=0,ja=0):
        d=pickle.load(open(f'/home/claude/work/sc/two_{t}.pkl','rb'));s.sign=sign;s.x=d['x'];s.o=d['o'];s.eo=np.hypot(d['er'],jo);s.p=d['tau'];s.ep=np.hypot(d['sig'],jp);s.W=loadpos(sid,'/home/claude/work/gd');s.ea=np.hypot(s.W[:,4],ja);s.ref=2700.
    def los(s,t,q):P,e=np.exp(q[0]),q[1];E=kep(T2*(t-q[2])/P,e);return (np.cos(E)-e)*np.sin(q[3])+np.sqrt(1-e*e)*np.sin(E)*np.cos(q[3])
    def clocks(s,q,full=False):
        z=s.los(s.x,q);n=len(z);O=np.zeros((2*n,5));O[:n,0]=1;O[n:,1]=1;O[:n,2]=(s.x-s.ref)/1e3;O[n:,3]=(s.x-s.ref)/1e3;O[:n,4]=0
        A=np.zeros((2*n,6));A[:,:4]=O[:,:4];A[:n,4]=z;A[n:,5]=z;y=np.r_[s.o,s.p];w=1/np.r_[s.eo,s.ep];c=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];r=(y-A@c)*w;return (r,c) if full else r
    def best(s,Ps):
        b=None
        for P in Ps:
            for e in(.1,.45):
                for k in range(6):
                    for w in(0,2.,4.):
                        r=least_squares(s.clocks,[np.log(P),e,2000+k*P/6,w],bounds=([5,0,-1e5,-20],[11,.95,1e5,20]),x_scale=[.05,.1,.1*P,.3],max_nfev=60)
                        if b is None or r.cost<b.cost:b=r
        return b
    def pos(s,orb,full=False):
        W=s.W;sn,cs=np.sin(W[:,1]),np.cos(W[:,1]);y=(W[:,0]-1200)/YR;P,e,tp=orb;E=kep(T2*(W[:,0]-tp)/P,e);X,Y=np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E);A=np.c_[sn,cs,W[:,2],y*sn,y*cs,X*cs,X*sn,Y*cs,Y*sn];w=1/s.ea;c=np.linalg.lstsq(A*w[:,None],W[:,3]*w,rcond=None)[0];return c,(W[:,3]-A@c)*w,A
def ti(A,B,Fq,G):
    p=(A*A+B*B+Fq*Fq+G*G)/2;q=A*G-B*Fq;a=np.sqrt(p+np.sqrt(max(0,(p-q)*(p+q))));i=np.degrees(np.arccos(np.clip(q/a**2,-1,1)));s1=np.arctan2(B-Fq,A+G);s2=np.arctan2(-B-Fq,A-G);return a,i,np.degrees((s1+s2)/2)%180,np.degrees((s1-s2)/2)%180
if __name__=='__main__':
    t,sid,Pmin,Pmax=sys.argv[1:5];s=F(t,sid);b=s.best(np.geomspace(float(Pmin),float(Pmax),6));r,c=s.clocks(b.x,True);n=len(s.x);dof=2*n-10
    k1=max(1,np.sqrt((r[:n]**2).sum()/(n*dof/(2*n))));k2=max(1,np.sqrt((r[n:]**2).sum()/(n*dof/(2*n))));s.eo*=k1;s.ep*=k2;b=s.best(np.geomspace(float(Pmin),float(Pmax),6));r,c=s.clocks(b.x,True)
    rng=np.random.default_rng(0);B=[];x0=(s.x,s.o,s.eo,s.p,s.ep);Y=np.r_[s.o,s.p]-r*np.r_[s.eo,s.ep]
    for _ in range(300):
        s.o=Y[:n]+rng.normal(0,s.eo);s.p=Y[n:]+rng.normal(0,s.ep);z=least_squares(s.clocks,b.x,bounds=([5,0,-1e5,-20],[11,.95,1e5,20]),x_scale=[.05,.1,100,.3]);cc=s.clocks(z.x,True)[1];sg=1 if cc[4]>0 else -1;B.append([np.exp(z.x[0]),z.x[1],z.x[2],np.degrees(z.x[3])%360 if sg>0 else (np.degrees(z.x[3])+180)%360,abs(cc[4]),abs(cc[5]),-cc[5]/cc[4]])
    s.x,s.o,s.eo,s.p,s.ep=x0;B=np.array(B);w0=np.median(B[:,3]);nm='P e tp w_pair eclipse_s pulse_s ratio'.split();print('==',t,'clocks chi2 %.1f / %d'%(2*b.cost,dof),'error scale',round(k1,2),round(k2,2))
    for j,m in enumerate(nm):print('  ',m,np.round(np.percentile(B[:,j],[2.5,16,50,84,97.5]),3))
    pickle.dump(dict(x=b.x,B=B,k=(k1,k2)),open(f'tri_{t}.pkl','wb'))
