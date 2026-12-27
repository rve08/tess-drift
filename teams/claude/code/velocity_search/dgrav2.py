
import sys; sys.path.insert(0,'/home/claude/tess-drift/bulk')
from dsingle import *
from tbfit import run
from scipy.optimize import least_squares,brentq
from multiprocessing import Pool
L=[(55253556,5546912746259067264,1.95,-1,'TIC 55253556'),(158631654,2102510053312028928,2.4,1,'TIC 158631654'),(265613590,6509024934249557376,1.74,1,'DV Gru'),(290605303,4631159812464321792,2.10,1,'TIC 290605303'),(244685313,2029046561868052992,2.26,-1,'TIC 244685313'),(396134795,2879521967035566208,2.48,-1,'V707 And')]
def get(tic,sid):
    f=W+'tb/ds_%d_0.npy'%tic
    if os.path.exists(f): return np.load(f)
    if tic==265613590: return np.load(W+'tb/ecl_dvgru.npy')
    R,_=single(tic,sid); np.save(f,R); return R
def job(a):
    tic,sid,M12,sg,nm=a; R=get(tic,sid); e=EB.loc[sid]; f0=float(e.frequency); P1=1/f0; r=OR.loc[sid]; v=lambda c:float(r[c])
    if tic==265613590: R=R[R[:,4]<103.5]
    tobs=BT+float(e.reference_time)+(R[:,0]+float(e.derived_primary_ecl_phase))*P1+R[:,2]; er=np.hypot(R[:,3],12/86400); k=er*86400<120; tobs,er,R=tobs[k],er[k],R[k]
    a0=v('semi_major_axis')/v('parallax'); P2,e2=v('period'),v('eccentricity'); inc=np.radians(v('inclination')); w2=np.radians(v('arg_periastron'))+(np.pi if sg<0 else 0); Tp=REF+v('t_periastron')+BT
    sig=np.array([v('period_error'),v('eccentricity_error'),np.radians(v('arg_periastron_error')),v('t_periastron_error')])
    m1,m2=M12*.68,M12*.32; mm=lambda s:brentq(lambda m:m**3/(M12+m)**2-(s*a0)**3/(P2/365.25)**2,.005,60); t0=float(np.median(tobs)); T1=tobs[np.argmin(np.abs(tobs-t0))]; lo,hi=tobs.min()-3,tobs.max()+3
    def tim(q,node):
        P1_,T1_,h1,k1,s,p2,ee,w,tp=q; ee=np.clip(ee,0,.9); f=np.pi/2-w; E=2*np.arctan2(np.sqrt(1-ee)*np.sin(f/2),np.sqrt(1+ee)*np.cos(f/2)); Tc=tp+p2*(E-ee*np.sin(E))/(2*np.pi); Tc+=p2*np.round((t0-Tc)/p2)
        Q,_,_=run(np.r_[m1,m2,mm(max(s,.05)),P1_,T1_,h1,k1,p2,Tc,ee*np.cos(w),ee*np.sin(w),inc,node],t0,lo,hi); z=np.sort(Q[Q[:,1]==0][:,0]); j=np.clip(np.searchsorted(z,tobs),1,len(z)-1); return np.where(np.abs(z[j]-tobs)<np.abs(z[j-1]-tobs),z[j],z[j-1])
    g0=np.array([P2,e2,w2,Tp]); out=[]
    for node,lab in ((0.,'same way round'),(np.pi,'opposite way')):
        best=None
        for e1 in (0.,.01):
            q=np.r_[P1,T1,e1,0.,1.,g0]
            for _ in range(6):
                d=tobs-tim(q,node); n=np.round((tobs-T1)/P1); c=np.polyfit(n,d,1,w=1/er); q[0]+=c[0]; q[1]+=c[1]
            def res(x):
                try: d=np.clip((tobs-tim(x,node))/er,-60,60)
                except Exception: d=np.full(len(tobs),60.)
                return np.r_[d,(x[5:]-g0)/sig,x[2]/.02,x[3]/.02]
            sc=np.r_[2e-6,2e-4,1e-3,1e-3,.01,sig*.3]; x0=q.copy(); sx=lambda u:x0+sc*(u-100.)
            s=least_squares(lambda u:res(sx(u)),np.full(9,100.),diff_step=5e-3,loss='soft_l1',f_scale=2.5,max_nfev=60); s.xx=sx(s.x); s.sc=sc
            if best is None or s.cost<best.cost: best=s
        x=best.xx; d=(tobs-tim(x,node))*86400; ch=float(np.sum(np.minimum((d/86400/er)**2,25))/max(len(d)-5,1)); J=best.jac; C=np.linalg.pinv(J.T@J)*max(ch,1); 
        out.append('%s, %s: size %.4f +- %.4f, dark body %.2f Suns, scatter %.0f s, chi2/dof %.2f, e1 %.4f, lap %.1f e2 %.3f | per sector %s'%(nm,lab,x[4],np.sqrt(C[4,4])*best.sc[4],mm(x[4]),1.4826*np.median(np.abs(d-np.median(d))),ch,np.hypot(x[2],x[3]),x[5],x[6],' '.join('%d:%.0f(%d)'%(q,np.average(d[R[:,4]==q],weights=1/er[R[:,4]==q]**2),(R[:,4]==q).sum()) for q in np.unique(R[:,4]))))
    # share of the light: size = 1/(1-f(1+M12/M3))
    s=[float(o.split('size ')[1].split()[0]) for o in out]; f=[(1-1/q)/(1+M12/mm(q)) for q in s]; out.append('   light share of the dark body %s %%'%' / '.join('%.2f'%(100*q) for q in f)); return '\n'.join(out)
if __name__=='__main__':
    with Pool(2) as p:
        for o in p.imap(job,[(t,i,m*f,g,'%s (pair %.2f)'%(n,m*f)) for t,i,m,g,n in L[:5] for f in (.85,1.,1.15)]): print(o,flush=True)
