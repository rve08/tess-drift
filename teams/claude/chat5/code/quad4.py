# physics instead of free sizes: two masses give every delay (travel time + gravity for flat orbits), Gaia gives the orbit
import sys;sys.path.insert(0,'code')
from quad3 import *
import quad3
def phys(s,g,mA,mB,sg,P,e,Tp,w,i,grav=True):
    m=mA+mB;a=(m*(P/365.25)**2)**(1/3);C=499.0048;G,M=shapes(s.x,P,e,Tp,w);o=np.zeros(len(s.x))
    for p,me,ot in(('A',mA,mB),('B',mB,mA)):
        k=np.char.startswith(s.k,p);z=(sg if p=='A' else -sg)*a*ot/m*np.sin(i)*C*G
        if grav:z=z+15/16/np.pi*s.q.P[p]**2/P*(ot/m)*(1-e*e)**-1.5*8/15*M*DAY
        o+=k*z
    return o
def fit(s,g,grav=True,n=4000):
    f=lambda k:float(g[k]);P0,dP,e0,de,T0,dT,w0,dw,i0=f('P_out_d'),f('P_out_err'),f('e'),f('e_err'),f('t_peri_btjd_tcb'),f('t_peri_err'),np.radians(f('omega_deg')),np.radians(f('omega_err')),np.radians(f('incl_deg'));B=np.stack(s.base,1)/(s.e*s.f)[:,None];Q=np.linalg.qr(B)[0];pr=lambda y:y/(s.e*s.f)-Q@(Q.T@(y/(s.e*s.f)));yy=pr(s.y);best=None
    def r(v,sg):return np.r_[yy-pr(phys(s,g,np.exp(v[0]),np.exp(v[1]),sg,P0+v[2]*dP,np.clip(e0+v[3]*de,0,.95),T0+v[4]*dT,w0+v[5]*dw,i0,grav)),v[2:6]]
    for sg in(1,-1):
        for a in(.5,1.5,3.):
            for b in(.5,1.5,3.):
                z=least_squares(r,[np.log(a),np.log(b),0,0,0,0],args=(sg,),x_scale=[.2,.2,1,1,1,1],max_nfev=80)
                if best is None or z.cost<best[0].cost:best=(z,sg)
    z,sg=best;C=np.linalg.pinv(z.jac.T@z.jac);rng=np.random.default_rng(1);V=rng.multivariate_normal(z.x,C,4000);return 2*z.cost,sg,z.x,np.sqrt(np.diag(C)),np.exp(V[:,:2]),(r(z.x,sg)[:-4]**2).sum()
if __name__=='__main__':
    for t in map(int,sys.argv[1:]):
        g=GA[t];s=T_(t);print('==',t,'steady %.0f'%s.line,'n',len(s.y),'free sizes %.0f'%s.best(*[float(g[k]) for k in('P_out_d','P_out_err','e','t_peri_btjd_tcb','t_peri_err')],np.radians(float(g['omega_deg'])),True)[0])
        for gr in(True,False):
            c,sg,x,er,V,ct=fit(s,g,gr);plx=float(g['parallax_mas']);a=((V.sum(1))*(float(g['P_out_d'])/365.25)**2)**(1/3);al=float(g['photocentre_a_mas'])/plx/a;fB=V[:,1]/V.sum(1)
            print('   %s: misfit %.0f (clocks %.0f), pair A %.2f+-%.2f, pair B %.2f+-%.2f Suns, sign %+d; shifts in Gaia errors: P %.1f e %.1f Tp %.1f w %.1f; light centre/orbit %.3f -> light of A %.2f or %.2f'%('travel+gravity' if gr else 'travel only   ',c,ct,np.exp(x[0]),V[:,0].std(),np.exp(x[1]),V[:,1].std(),sg,*x[2:],np.median(al),*[np.median(q) for q in (V[:,0]/V.sum(1)+al,V[:,0]/V.sum(1)-al)]))
