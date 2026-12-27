# Own check of the sliding light centre of V548 Cyg. Rule: RULE_check_v548cyg.md
import sys,csv,json;sys.path.insert(0,'code')
import numpy as np,ap
from scipy.optimize import least_squares
S_='x';TIC='x';csv.field_size_limit(10**9)
def load():
    ph={}
    for r in csv.DictReader(open(f'gaia/{TIC}.csv')):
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
