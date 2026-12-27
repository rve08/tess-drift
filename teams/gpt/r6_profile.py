"""Check sensitivity to fitting the noise separately, period aliases, instrument offset, and the RV sign."""
from r6_fit import *
from scipy.optimize import minimize
def solve(mode,extra=None):
    rng=np.arange(3) if mode=='joint' else np.array([0,1] if mode=='time' else [2])
    def obj(z,final=False):
        jit=np.zeros(3);jit[rng]=z
        m=Problem(mode,jit,extra=extra)
        out=m.fit()
        v=out['chi']+2*np.log(m.sig[m.sel]).sum()
        if final:
            print(mode,'noise',np.round(jit,3),'q',np.round(out['q'],4),'objective',round(v,5))
            return jit,v,out
        return v
    best=minimize(obj,np.array([15.,7.,1.])[rng],bounds=[(0,40)]*len(rng),method='Nelder-Mead',options={'xatol':1e-4,'fatol':1e-7})
    assert best.success
    return obj(best.x,True)
def scan():
    j=jitfit()
    # Profile both amplitudes by projection. Frequency and phase variables avoid a
    # poorly conditioned epoch at remote aliases. The timing scale is positive.
    p=Problem(jitter=j)
    def proj(m):
        x=m*p.W
        return x-p.B@(p.inv@x)
    z=proj(y[:,None])[:,0]
    def fg(par,sign):
        f,e,mu,w=par
        P=1000/f; T=1950+mu*P
        v,J=design([P,e,T,w,1.,1.])
        h=proj(np.column_stack([v,J[:,:4]]))
        g=h[:,0];D=h[:,1:]
        a=max(0,z[:nt]@g[:nt]/(g[:nt]@g[:nt]))
        b=sign*max(0,sign*z[nt:]@g[nt:]/(g[nt:]@g[nt:]))
        scale=np.where(kind==2,b,a)
        res=z-scale*g
        grad=-2*(res*scale)@D
        return res@res,np.array([-(grad[0]+mu*grad[2])*P/f,grad[1],grad[2]*P,grad[3]])
    seeds=[]
    for r in read('r5_fits_32000625.csv'):
        if r['stage']!='joint':continue
        P,e,T,w,A=map(float,[r['P_d'],r['e'],r['Tperi_btjd'],r['omega_deg'],r['K_s']])
        seeds.append(np.array([P,max(.0001,e),T+P*round((1950-T)/P),np.deg2rad(w),min(A,999999.),18.]))
    for r in read('r5_rvscan.csv'):
        if r['tic']!=tic:continue
        P,e,T=map(float,[r['P'],r['e'],r['tp']])
        for w in [0,np.pi/2,np.pi,-np.pi/2]:
            seeds.append(np.array([P,max(e,.0001),T+P*round((1950-T)/P),w,400.,18.]))
    for P in [385,394,640,750,762,1100,1480,2200]:
        for e in [.15,.6,.87]:
            for w in [0,np.pi/2,np.pi,-np.pi/2]:
                seeds.append(np.array([P,e,1950.,w,350.,18.]))
    out=[];stalled=0
    for sign in [1,-1]:
      for s in seeds:
        P,e,T,w,*_=s
        if sign==-1 and abs(P-750)>130:continue
        f=1000/P
        bounds=[(max(.0333333,f-.14),min(25,f+.14)),(0,.95),(None,None),(None,None)]
        opt=minimize(fg,[f,e,(T-1950)/P,w],args=(sign,),method='L-BFGS-B',jac=True,bounds=bounds,
                   options=dict(maxiter=450,maxls=60,ftol=1.e-10))
        if not opt.success:stalled+=1
        out.append(dict(sign=sign,seed_P=s[0],P=1000/opt.x[0],e=opt.x[1],chi=opt.fun,converged=opt.success))
    rows=sorted(out,key=lambda r:r['chi'])
    save('r6_search.csv',rows)
    print('starts',len(rows),'stalled',stalled,'best',rows[0])
    for sign in [1,-1]:
        print(sign,next(r for r in rows if r['sign']==sign and ((sign==-1) or abs(r['P']/750-1)>.05)))
if __name__=='__main__':
    j,v,a=solve('joint');jt,vt,b=solve('time');jr,vr,d=solve('rv')
    print('profile likelihood',v-vt-vr,chi2.sf(v-vt-vr,4))
    f=triple(jt+jr)
    print('separate jitter joint',f[0]['q'],'delta',f[0]['chi']-f[1]['chi']-f[2]['chi'])
    off=np.r_[[float(r['source']=='qlp') for r in tess.rows],np.zeros(len(tr))]
    _,v2,w=solve('joint',off)
    print('offset',w['co'][-1],v-v2)
    scan()
