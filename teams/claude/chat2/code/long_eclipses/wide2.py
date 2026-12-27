# For every edge-on slow orbit: (1) is Gaia's short pair period seen in ASAS-SN + Gaia light? (2) do faint nights repeat with the slow lap, and where?
import sys,json,csv,os,pickle,numpy as np;exec(open('/home/claude/rv/le/box.py').read())
W='/home/claude/rv/';G={r['gaia_dr4']:r for r in csv.DictReader(open(W+'g2t/list.csv'))};NS={}
for r in json.load(open(W+'le/nss_all.json')): NS.setdefault(r['source_id'],[]).append(r)
F=lambda r,k:float(r[k]) if r.get(k) not in(None,'','NaN','nan') else np.nan
Z0=2457936.875-2457000
if os.path.exists(W+'le/big_info.json'):
    for g,r in json.load(open(W+'le/big_info.json')).items():
        p=1/float(r['frequency']);G[g]=dict(G=r['gmag'],pair_period_d=p,main_eclipse_btjd=float(r['reference_time'])-1802.5+float(r['derived_primary_ecl_phase'] or 0)*p,depth1_mag=r['derived_primary_ecl_depth'] or 0,dur1_d=float(r['derived_primary_ecl_duration'] or .05)*p);NS[g]=[r]
def conj(P,e,w,tp):
    o=[]
    for f in(np.pi/2-w,3*np.pi/2-w):
        E=2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(f/2));o.append(tp+(E-e*np.sin(E))*P/2/np.pi)
    return o
def gaia(g):
    f=W+f'le/gp/{g}.csv'
    if not os.path.exists(f): return np.zeros((0,3))
    R=np.array(sorted((F(r,'g_obs_time')-1802.5,F(r,'g_flux')) for r in csv.DictReader(open(f))));R=R[np.isfinite(R).all(1)];y=R[:,1]/np.median(R[:,1]);sd=max(1.48*np.median(abs(y-1)),.002);return np.c_[R[:,0],y,np.full(len(y),sd)]
import ctypes as CT
LL=CT.CDLL(W+'le/lap.so');LL.scan.argtypes=[CT.c_int]+[CT.POINTER(CT.c_double)]*3+[CT.c_int,CT.POINTER(CT.c_double)]+[CT.c_double]*4+[CT.POINTER(CT.c_double)];dp=lambda x:x.ctypes.data_as(CT.POINTER(CT.c_double))
def lapscore(O,T0,P,h):
    n=np.round((O[:,0]-T0)/P);x=O[:,0]-T0-n*P;i=np.where(abs(x)<h)[0]
    if len(i)<2: return 0,0,0,0
    a=(n[i]-n[i].min()).astype(int);w=1/O[i,2]**2;d=1-O[i,1];sw=np.bincount(a,w);sd=np.bincount(a,w*d);k=sw>0;z=sd[k]/np.sqrt(sw[k]);z=np.clip(z,-8,8);N=k.sum();return z.sum()/np.sqrt(N) if N>1 else 0,N,(z>3).sum(),sd.sum()/sw.sum()
def star(g):
    r=G[g];f=W+f'le/as/{g}.csv';A=asas(g) if os.path.exists(f) and os.path.getsize(f)>2000 else np.zeros((0,3));X=gaia(g)
    if len(A)<150: return dict(g=g,few=len(A))
    O=np.r_[A,X];O=O[np.argsort(O[:,0])];P=float(r['pair_period_d']);T0=float(r['main_eclipse_btjd']);D=1-10**(-.4*float(r['depth1_mag'] or 0));dur=float(r['dur1_d'] or .2)
    h=min(max(.03,.25*dur),.08*P);span=max(abs(O[:,0]-T0).max(),1);qs=P*(1+np.arange(-4e-4,4e-4,.2*h/span));S=[score(A,T0,q,h) for q in qs];j=int(np.argmax([s[1] for s in S]));sh=dict(P=qs[j],depth=S[j][0],sig=S[j][1],n=S[j][2],listed=D)
    # how well does the short clock explain it? depth over the listed one
    orb=[]
    for u in NS.get(g,[]):
        if u['solution_type'] in('Orbital','SB1','AstroSpectroSB1','SB2'):
            Pl,e,w,tp=F(u,'period'),F(u,'eccentricity'),np.radians(F(u,'arg_periastron')),F(u,'t_periastron')+Z0
            if np.isfinite([Pl,e,w,tp]).all(): orb.append((u['solution_type'],Pl,max(F(u,'period_error'),1e-3),e,w,tp,F(u,'inclination')))
    d=1-O[:,1];i=np.where((d>.025)&(d/O[:,2]>3.5))[0];i=i[np.argsort(-d[i]/O[i,2])][:25];best=(0.,);tO,dO,wO=[np.ascontiguousarray(z,float) for z in(O[:,0],1-O[:,1],1/O[:,2]**2)]
    for s_,Pl,sP,e,w,tp,inc in orb:
        lo,hi=Pl-max(4*sP,.004*Pl),Pl+max(4*sP,.004*Pl)
        for H in(.12,.3,.6):
            H=min(H,.02*Pl);qs=np.arange(lo,hi,.4*H*Pl/4400)
            bb=np.array([best[0]]+[0.]*6);an=O[i,0].copy();LL.scan(len(O),dp(tO),dp(dO),dp(wO),len(an),dp(an),lo,hi,.4*H*Pl/4400,H,dp(bb))
            if bb[0]>best[0]:
                c=conj(Pl,e,w,tp);off=min((((bb[2]-x)/Pl+.5)%1-.5 for x in c),key=abs);best=(*bb,s_,off,inc,e)
    return dict(g=g,short=sh,best=best,orb=orb,nf=len(i),nn=len(A),ng=len(X))
if __name__=='__main__':
    L=[x[0] for x in json.load(open(W+'le/'+sys.argv[2]))][int(sys.argv[1])::2];out={}
    pf=W+f'le/{sys.argv[2][:3]}_{sys.argv[1]}.pkl'
    if os.path.exists(pf): out=pickle.load(open(pf,'rb'))
    for g in L:
        if g in out and not out[g].get('few',1)==0 and 'best' in out[g]: continue
        if not os.path.exists(W+f'le/as/{g}.csv'): continue
        try: out[g]=star(g)
        except Exception as x: out[g]=dict(g=g,err=repr(x)[:200])
        pickle.dump(out,open(pf,'wb'))
    print('done',len(out))
