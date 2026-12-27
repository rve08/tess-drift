# Own check of the sliding light centre of V548 Cyg. Rule: RULE_check_v548cyg.md
import sys,csv,json;sys.path.insert(0,'code')
import numpy as np,ap
from scipy.optimize import least_squares
S_='2137780359106512640';csv.field_size_limit(10**9)
def load():
    ph={}
    for r in csv.DictReader(open('gaia/165310952.csv')):
        try:ph[r['transit_id']]=float(r['g_flux'])
        except ValueError:pass
    V=[]
    for r in csv.DictReader(open(f'astro/{S_}.csv')):
        if not r['parallax_factor_al'].strip():continue
        t,psi,w,e,u=(ap.arr(r[k]) for k in('obs_time_tcb','scan_pos_angle','centroid_pos_al','centroid_pos_error_al','used_by_agis_al'));k=[i for i in range(1,len(t)) if u[i].lower()=='true' and w[i].lower() not in('nan','null','')]
        if len(k)<3:continue
        x=np.array([float(w[i]) for i in k]);m=np.median(x);g=abs(x-m)<5*max(.05,1.4826*np.median(abs(x-m)));n=g.sum();a=np.radians(np.mean([float(psi[i]) for i in k]));g_=r['g_mag'].strip();V.append((np.mean([int(t[i]) for i in k])/86400e9-1802.5+float(r['obs_time_bary_corr'])/86400e9,np.sin(a),np.cos(a),float(r['parallax_factor_al']),x[g].mean(),max(x[g].std(ddof=1)/np.sqrt(n),.02),r['multipeak'].lower()[:1]=='t',r['blended'].lower()[:1]=='t',float(g_) if g_ and g_.lower() not in('nan','null') else np.nan,ph.get(r['transit_id'],np.nan)))
    return np.array(sorted(V),float)
class M:
    def __init__(s,V,F,fl=.05,keep=None):
        s.t,s.s,s.c,s.pf,s.w,s.e=V[:,:6].T;s.F=F;s.yr=(s.t-900)/365.25;s.k=np.ones(len(V),bool) if keep is None else keep;s.B=np.c_[s.s,s.c,s.pf,s.yr*s.s,s.yr*s.c];s.fl=fl;s.W=s.k/np.hypot(s.e,fl);s.Q=np.linalg.qr(s.B*s.W[:,None])[0];y=s.w*s.W;s.y=y-s.Q@(s.Q.T@y);s.line=(s.y**2).sum()
    def pr(s,H):H=H*s.W[:,None];return H-s.Q@(s.Q.T@H)
    def H4(s,P,e,Tp,g=None):X,Y=ap.kep(s.t,P,e,Tp);H=np.c_[X*s.c,X*s.s,Y*s.c,Y*s.s];return H if g is None else H*g[:,None]
    def plain(s,q):H=s.pr(s.H4(np.exp(q[0]),q[1],q[2]*np.exp(q[0])));z=np.linalg.lstsq(H,s.y,rcond=None)[0];return s.y-H@z,z
    def slide(s,q):
        """light centre = r(t) (rho/F - 1) up to a constant factor; rho = f/m"""
        H=s.pr(s.H4(np.exp(q[0]),q[1],q[2]*np.exp(q[0]),q[3]/s.F-1));z=np.linalg.lstsq(H,s.y,rcond=None)[0];return s.y-H@z,z
    def best(s,kind,P0=None,fixP=False,rho=(.3,.6,.9)):
        b=None
        for P in([P0] if P0 else np.geomspace(500,6000,12)):
            for e in(.1,.4):
                for ph in np.arange(0,1,.2):
                    for r in(rho if kind=='slide' else (0,)):
                        x0=[np.log(P),e,ph+1000/P]+([r] if kind=='slide' else []);lo=[np.log(P)-(1e-6 if fixP else .4),0,-50]+([-3] if kind=='slide' else []);hi=[np.log(P)+(1e-6 if fixP else .4),.9,50]+([3.] if kind=='slide' else [])
                        try:q=least_squares(lambda q:getattr(s,kind)(q)[0],x0,bounds=(lo,hi),x_scale=[.03,.1,.05]+([.1] if kind=='slide' else []),max_nfev=40)
                        except Exception:continue
                        if b is None or q.cost<b.cost:b=q
        return 2*b.cost,b.x
if __name__=='__main__':
    V=load();g=V[:,8];ph=V[:,9];print('visits',len(V),'multipeak %d blended %d'%(V[:,6].sum(),V[:,7].sum()),'brightness from photometry for',np.isfinite(ph).sum())
    F1=10**(-.4*(g-np.nanmedian(np.sort(g)[:len(g)//2])));F2=ph/np.nanpercentile(ph,75);F=np.where(np.isfinite(ph),F2,F1);ok=np.isfinite(F);print('F: min %.2f, visits below 0.9: %d, below 0.7: %d'%(np.nanmin(F),(F<.9).sum(),(F<.7).sum()),'photometry vs g_mag scatter %.3f'%np.nanstd(F1-F2));V,F=V[ok],F[ok]
    fl=.05;keep=np.ones(len(V),bool)
    for it in range(6):
        m=M(V,F,fl,keep);cB,qB=m.best('slide');r=m.slide(qB)[0];n=keep&(abs(r)<5);dof=keep.sum()-13
        if (n==keep).all() and abs(cB/dof-1)<.05:break
        keep=n;fl=fl*np.sqrt(cB/dof) if cB>0 else fl
    m=M(V,F,fl,keep);cB,qB=m.best('slide');cA,qA=m.best('plain');z=m.slide(qB)[1];a,i,w,O=ap.TI(z);print('floor %.3f mas, kept %d of %d, straight line %.0f'%(fl,keep.sum(),len(V),m.line));print('A plain orbit: chi2 %.0f P %.0f e %.2f'%(cA,np.exp(qA[0]),qA[1]));print('B sliding: chi2 %.0f P %.0f d (%.2f yr) e %.2f Tp %.0f rho=f/m %.3f | size for F=inf %.2f mas tilt %.1f w %.1f node %.1f'%(cB,np.exp(qB[0]),np.exp(qB[0])/365.25,qB[1],qB[2]*np.exp(qB[0]),qB[3],a,i,w,O))
    np.savez('out/v548_fit.npz',V=V,F=F,keep=keep,fl=fl,qA=qA,qB=qB)
    # 2. shuffled brightness, orbit refitted from the plain solution
    rng=np.random.default_rng(1);G=[];k=np.where(keep)[0]
    for j in range(200):
        F_=F.copy();F_[k]=F[rng.permutation(k)];mm=M(V,F_,fl,keep);b=min((least_squares(lambda q:mm.slide(q)[0],[*qA,r],bounds=([np.log(300),0,-50,-3],[np.log(9000),.9,50,3]),x_scale=[.03,.1,.05,.1],max_nfev=25).cost*2 for r in(.3,.8)));G.append(cA-b)
    print('gain of B over A: real %.0f, shuffled median %.0f max %.0f'%(cA-cB,np.median(G),max(G)),flush=True)
