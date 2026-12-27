import sys;sys.path.insert(0,'code')
import numpy as np,ap
from scipy.optimize import least_squares
V=ap.load('1864027076460205440');p=ap.Pos(V);print('visits',len(V),'kept',p.n,'floor %.3f'%p.floor,'multipeak %d blended %d'%(V[:,6].sum(),V[:,7].sum()),'straight line chi2 %.0f deg2 %.0f deg3 %.0f smooth %.0f'%(p.chi_line,p.poly(2),p.poly(3),p.chi_poly),'median err %.3f'%np.median(p.e))
def scan(p,top=8):
    B=[]
    for P in np.geomspace(100,9000,110):
        for e in(0,.35,.65):
            for k in range(1 if e==0 else 8):B.append((p.free(P,e,1000+k*P/8)[0],P,e,(1000+k*P/8)/P))
    B.sort();O=[]
    for c,P,e,f in B[:60]:
        if any(abs(np.log(P/o[4]))<.02 for o in O):continue
        def r(q):
            P_=np.exp(q[0]);X,Y=ap.kep(p.t,P_,q[1],q[2]*P_);H=p.pr(np.c_[X*p.c,X*p.s,Y*p.c,Y*p.s]);z=np.linalg.lstsq(H,p.y,rcond=None)[0];return (p.y-H@z)[p.keep]
        s=least_squares(r,[np.log(P),e,f],bounds=([np.log(60),0,-50],[np.log(40000),.93,50]),x_scale=[.02,.1,.05],max_nfev=80);O.append((2*s.cost,np.exp(s.x[0]),s.x[1],s.x[2]*np.exp(s.x[0]),P))
        if len(O)>=top:break
    return sorted(O)
O=scan(p);print([(round(o[0]),round(o[1]),round(o[2],2),round(o[3])) for o in O])
b=O[0];fl=np.sqrt(np.median(p.e)**2+p.floor**2);c,q=p.free(*b[1:4]);print('size %.2f mas tilt %.1f w %.1f node %.1f'%ap.TI(q),'resid scale %.2f'%np.sqrt(b[0]/(p.n-12)))
t=np.sort(p.t);r=p.W;X=np.c_[p.base];
