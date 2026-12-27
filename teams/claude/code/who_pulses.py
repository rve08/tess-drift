# Which star pulsates? During the pair's main eclipse part of one star is hidden. If that star pulsates, its pulses get weaker (in light units); if the third star pulsates, nothing changes.
import sys,json,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import shared as sh,clock3 as c3
def run(tic,edges,sg=8,rounds=5,nt=400):
    D=c3.load(tic);r,ck=sh.clock(tic);P=ck['p'][1];T0=ck['p'][0];oc=ck['p'][2];z=dict(np.load(f'/home/claude/tess/lc/{tic}.npz'));t,f,s=z['t'],z['f'],z['s'];ok=np.isfinite(t)&np.isfinite(f);t,f,s=t[ok],f[ok].astype(float),s[ok]
    A=np.abs(D['Z']);K=[k for k in range(len(D['F'])) if np.median(A[:,k]/D['E'])>sg];F=D['F'][K];Q=[q for q in np.unique(s) if (s==q).sum()>5000];ph=np.empty(len(t));pul=np.zeros(len(t));tr=np.zeros(len(t))
    for q in Q:m=s==q;ph[m]=((t[m]-T0-oc.get(int(q),0)/86400)/P)%1
    use=np.isin(s,Q);near=lambda a,c:np.abs((a-c+.5)%1-.5);out=use&(near(ph,0)>.11)&(near(ph,.5)>.11);bi=np.minimum((ph*nt).astype(int),nt-1);c=(np.arange(nt)+.5)/nt
    for it in range(rounds):
        y=f-pul-tr;T=np.array([np.median(y[use&(bi==k)]) for k in range(nt)]);pair=np.interp(ph,np.r_[c[-1]-1,c,c[0]+1],np.r_[T[-1],T,T[0]])
        for q in Q:
            m=np.where(s==q)[0];x=t[m]-t[m].mean();S=np.array([g(2*np.pi*v*x) for v in F for g in(np.cos,np.sin)]).T;u=x/14;B=np.array([np.ones(len(x)),u,u**2,u**3,u**4]).T;X=np.c_[S,B];d=f[m]-pair[m];w=out[m].copy()
            for _ in range(2):c2=np.linalg.lstsq(X[w],d[w],rcond=None)[0];rs=d-X@c2;w=out[m]&(np.abs(rs)<5*1.48*np.median(np.abs(rs[out[m]])))
            pul[m]=S@c2[:S.shape[1]];tr[m]=B@c2[S.shape[1]:]
    d=f-pair-tr;res=d-pul;g=1.48*np.median(np.abs(res[out]));rows=[]
    for lo,hi in edges:
        a=((ph+.5)%1)-.5 if hi<.25 else ph;i=use&(a>=lo)&(a<hi)&(np.abs(res)<8*g);v=np.array([(d*pul)[i&(s==q)].sum()/(pul**2)[i&(s==q)].sum() for q in Q]);rows.append(((lo+hi)/2,(d*pul)[i].sum()/(pul**2)[i].sum(),np.std(v,ddof=1)/np.sqrt(len(v)),np.median(f[i])/np.percentile(T,95)))
    return rows,len(F),len(Q),T
if __name__=='__main__':
    E=[(-.02,.02),(-.045,-.02),(.02,.045),(-.08,-.045),(.045,.08),(.12,.2),(.2,.28),(.28,.38),(.46,.49),(.49,.51),(.51,.54),(.62,.72),(.72,.8),(.8,.88)]
    for tic in sys.argv[1:]:
        R,n,m,T=run(tic,E);ref=np.mean([r[1] for r in R if .11<min(r[0]%1,1-r[0]%1) and abs(r[0]-.5)>.11]);print('=====',tic,n,'pulsations,',m,'sectors')
        for a,b,c,d in R:print('   phase %+.3f  light of the whole system %.3f   pulses %.3f +- %.3f'%(a,d,b/ref,c/ref),'main eclipse' if abs(a)<.05 else 'second eclipse' if abs(a-.5)<.04 else '')
        json.dump([list(map(float,r)) for r in R],open(f'data/who_{tic}.json','w'))
