# step 5: Gaia's positions per visit against the models found from eclipses alone. Free: size, angle on the sky, mirror, and the five numbers of a lone star
import sys;sys.path.insert(0,'code')
from s219m import *
import ap
L2=ctypes.CDLL('./code/tbw.so');L2.where3.argtypes=[dp,ctypes.c_double,ctypes.c_double,ctypes.c_int,dp,dp]
def path(q,t):o=np.argsort(t);out=np.zeros((len(t),3));tt=np.ascontiguousarray(t[o]);L2.where3(par(q),T0,1/24.,len(t),tt,buf:=np.zeros(3*len(t)));out[o]=buf.reshape(-1,3);return out
class G_:
    def __init__(s):
        s.p=ap.Pos(ap.load('1383708278019279616'));p=s.p;print('Gaia visits',len(p.t),'kept',p.n,'noise %.3f mas'%p.floor,'straight line %.0f, smooth curve (degree 5) %.0f'%(p.chi_line,p.chi_poly))
    def misfit(s,q):
        X=path(q,s.p.t);b=None
        for mir in(1,-1):
            x,y=X[:,0],mir*X[:,1];H=s.p.pr(np.c_[x*s.p.c+y*s.p.s,-y*s.p.c+x*s.p.s]);z=np.linalg.lstsq(H,s.p.y,rcond=None)[0];c=((s.p.y-H@z)**2).sum()
            if b is None or c<b[0]:b=(c,np.hypot(*z),mir)
        return b
if __name__=='__main__':
    g=G_();R=pickle.load(open(sys.argv[1],'rb'));print('best by eclipses:')
    for c,x in R[:int(sys.argv[2]) if len(sys.argv)>2 else 30]:m=g.misfit(x);print('  lap %.1f eclipses %.0f | positions %.0f size %.3f mas/AU'%(np.exp(x[8]),c,m[0],m[1]))
