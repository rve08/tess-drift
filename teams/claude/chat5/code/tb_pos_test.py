# Dry run on quiet stars with a planted outer orbit: does D behave?
import sys;sys.path.insert(0,'code')
from tb_pos import *
import tb_post
def draws(f,n=400,seed=0):
    d,P,L,I,B,N=tb_post.load(f,n=n,seed=seed);return P,I,L
if __name__=='__main__':
    t=int(sys.argv[1]);f=sys.argv[2];sid=sys.argv[3];S=setup(t,PR[t],'both',TBP);S.jit=4.;P,I,L=draws(f);g=grav_only(S,P,I,L);print('gravity alone chi2 %.1f'%g[0],flush=True)
    rng=np.random.default_rng(int(sys.argv[4]) if len(sys.argv)>4 else 0);k=rng.integers(len(P));Po,e,Tp,w,i=outer(P[k]);a,O=3.8,rng.uniform(0,6.28);V=ap.load(sid);p0=ap.Pos(V);X,Y=ap.kep(p0.t,Po,e,Tp);u=a*(X*np.cos(w)-Y*np.sin(w));v=a*np.cos(i)*(X*np.sin(w)+Y*np.cos(w));V[:,4]+=(u*np.cos(O)-v*np.sin(O))*p0.c+(u*np.sin(O)+v*np.cos(O))*p0.s;pos=ap.Pos(V)
    print('planted draw',k,'P %.0f e %.2f Tp %.0f w %.0f i %.0f'%(Po,e,Tp,np.degrees(w),np.degrees(i)),'visits',pos.n,'floor before %.3f after %.3f'%(p0.floor,pos.floor),'chi2 line %.0f smooth %.0f'%(pos.chi_line,pos.chi_poly),flush=True)
    t0=time.time();ca,x=alone(pos,[(np.log(outer(p)[0]),outer(p)[1],outer(p)[2]/outer(p)[0]) for p in P[:60]]);print('positions alone chi2 %.1f P %.0f e %.2f Tp %.0f'%(ca,*x),round(time.time()-t0),'s',flush=True)
    J=joint(S,pos,P,I,nstart=4,verbose=True);b=J[0];print('joint %.1f  D %.1f'%(b[0],b[0]-ca-g[0]),'mirror' if b[1]<0 else 'direct','Po %.0f e %.2f i %.1f mutual %.1f (true %.1f)'%(outer(b[2])[0],outer(b[2])[1],b[2][9],imut(S.i0+b[2][4],b[2][9],b[2][10]),imut(S.i0+P[k][4],P[k][9],P[k][10])),round(time.time()-t0),'s')
