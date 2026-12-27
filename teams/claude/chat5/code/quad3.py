# the test of teams/claude/RULE_quad_laps.md
import sys,csv,pickle;sys.path.insert(0,'code')
from quad1 import *
import __main__;__main__.Q=Q
GA={int(r['tic']):r for r in csv.DictReader(open('data/quad_laps_c.csv'))};DAY=86400;APS=(140328928,)
def data(t):
    s=pickle.load(open(f'out/quad_{t}.pkl','rb'));o=[]
    for k in s.K:
        if (t,k) in((309025182,'A2'),(309025182,'B2'),(273919067,'B2')):continue
        for i in range(len(s.L)):
            r=eclipses(s,k,i)
            if len(r)==0 or s.E.get((k,i),(0,9))[1]>.004*(1 if k[1]=='1' else 1.5):continue
            P,T0,ph=s.P[k[0]],s.T[k[0]],s.K[k][1];m=np.median(r[:,1]);sc=1.4826*np.median(abs(r[:,1]-m)) if len(r)>2 else .0008;e=np.hypot(r[:,2],max(sc,2e-4));g=abs(r[:,1]-m)<5*e
            for q in r[g]:o.append((k,T0+(q[0]+ph)*P+q[1],q[1]*DAY,np.hypot(q[2],max(sc,2e-4))*DAY,s.L[i][0]))
    return s,o
def kepv(t,P,e,Tp):
    M=((t-Tp)/P*2*np.pi);m=np.mod(M+np.pi,2*np.pi)-np.pi;E=m+e*np.sin(m)
    for _ in range(50):E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
    v=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return v,m
def shapes(t,P,e,Tp,w):v,m=kepv(t,P,e,Tp);return (1-e*e)*np.sin(v+w)/(1+e*np.cos(v))+e*np.sin(w),v-m+e*np.sin(v)
class T_:
    def __init__(s,t,only=None):
        s.q,o=data(t);o=[x for x in o if only is None or x[0][0] in only];s.k=np.array([x[0] for x in o]);s.x,s.y,s.e=(np.array([x[j] for x in o],float) for j in(1,2,3));s.sec=np.array([x[4] for x in o]);s.pairs=sorted({k[0] for k in s.k});s.kinds=sorted(set(s.k));Po=float(GA[t]['P_out_d']);s.grav={p:s.q.P[p]**2/2/np.pi/Po*DAY>30 for p in s.pairs};s.t=t;s.base=[(s.k==k)*1. for k in s.kinds]+[(np.char.startswith(s.k,p))*(s.x-2800)/1000 for p in s.pairs]+([(s.k=='A2')*(s.x-2800)/1000] if t in APS and 'A2' in s.kinds else []);s.f=1.
        s.line,_=s.fit(None)
    def fit(s,orb,grav=True):
        C=list(s.base);
        if orb is not None:
            G,M=shapes(s.x,*orb)
            for p in s.pairs:C.append(np.char.startswith(s.k,p)*G*100)
            for p in s.pairs:
                if grav and s.grav[p]:C.append(np.char.startswith(s.k,p)*M*100)
        A=np.stack(C,1)/(s.e*s.f)[:,None];z=np.linalg.lstsq(A,s.y/(s.e*s.f),rcond=None)[0];r=s.y/(s.e*s.f)-A@z;n=len(s.base);s.A=A
        out=dict(zip([f'G{p}' for p in s.pairs],z[n:n+len(s.pairs)]*100)) if orb is not None else {};j=n+len(s.pairs)
        for p in s.pairs:
            if orb is not None and grav and s.grav[p]:out['M'+p]=z[j]*100;j+=1
        # gravity must be positive
        if grav and any(k[0]=='M' and v<0 for k,v in out.items()):
            sv=dict(s.grav)
            for k,v in out.items():
                if k[0]=='M' and v<0:s.grav[k[1]]=False
            c,o2=s.fit(orb,True);s.grav=sv
            for p in s.pairs:
                if sv[p]:o2.setdefault('M'+p,0.)
            return c,o2
        return (r**2).sum(),out
    def best(s,P,dP,e,Tp,dT,w,grav=True,n=5):
        b=None
        for a in np.linspace(-2,2,n):
            for c in np.linspace(-2,2,n):
                q=s.fit((P+a*dP,e,Tp+c*dT,w),grav)
                if b is None or q[0]<b[0]:b=(*q,P+a*dP,Tp+c*dT)
        return b
def run(t):
    g=GA[t];f=lambda k:float(g[k]);s=T_(t);P,dP,e,Tp,dT,w=f('P_out_d'),f('P_out_err'),f('e'),f('t_peri_btjd_tcb'),f('t_peri_err'),np.radians(f('omega_deg'));N=len(s.y)
    # error scale from the scatter inside the sectors (a free offset per sector and kind)
    c=0;d=0
    for k in s.kinds:
        for q in set(s.sec[s.k==k]):
            i=(s.k==k)&(s.sec==q)
            if i.sum()>1:m=np.average(s.y[i],weights=1/s.e[i]**2);c+=(((s.y[i]-m)/s.e[i])**2).sum();d+=i.sum()-1
    s.f=max(1,np.sqrt(c/d));s.line=s.fit(None)[0];full=c/s.f**2;ns=len({(k,q) for k,q in zip(s.k,s.sec)})
    print(f'== {t}: {N} eclipse times, {ns} sector means; error factor {s.f:.2f}; misfit: sector means free {full:.0f} ({N-ns} dof)')
    for gr in(True,False):
        b=s.best(P,dP,e,Tp,dT,w,gr);npar=len(s.base)+len(s.pairs)+(sum(s.grav.values()) if gr else 0);print('  %s: steady clocks %.0f, Gaia orbit %.0f (%d dof), size (s): %s | P %.0f Tp %.0f'%('with gravity' if gr else 'travel time only',s.line,b[0],N-npar,{k:round(v) for k,v in b[1].items()},b[2],b[3]))
        rng=np.random.default_rng(7);R=[]
        for j in range(300):
            p=rng.uniform(100,1500);q=s.best(p,dP/P*p,rng.uniform(0,.8),rng.uniform(0,p)+1000,dT/P*p,rng.uniform(0,2*np.pi),gr,3);R.append((q[0],q[1]['GA']*q[1].get('GB',-1)<0))
        R=np.array(R,float);print('     invented orbits: %.1f%% are at least as good; with opposite signs %.1f%%; best invented %.0f, median %.0f'%(100*(R[:,0]<=b[0]).mean(),100*((R[:,0]<=b[0])&(R[:,1]>0)).mean(),R[:,0].min(),np.median(R[:,0])))
        for p in s.pairs:
            u=T_(t,p);u.f=s.f;l=u.fit(None)[0];q=u.fit((b[2],e,b[3],w),gr);C=np.linalg.inv(u.A.T@u.A);j=len(u.base);print('     pair %s alone: steady %.0f, orbit %.0f; G %+.0f +- %.0f s'%(p,l,q[0],q[1]['G'+p],100*np.sqrt(C[j,j])),'M %+.0f'%q[1]['M'+p] if 'M'+p in q[1] else '')
    return s
if __name__=='__main__':
    for t in map(int,sys.argv[1:]):run(t)
