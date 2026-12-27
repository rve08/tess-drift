"""depth of both eclipses against time in every telescope: ASAS-3 V, ASAS-SN V and g, Gaia G, TESS"""
from dep2 import *
import csv
ST=json.load(open(D+'stf.json'))
try: ST.update(json.load(open(D+'stg.json')))
except Exception: pass
def clean(t,m,c=None):
    k=np.isfinite(t+m);t,m=t[k],m[k]
    if c is not None:
        c=np.array(c)[k]
        for v in set(c): m=np.where(c==v,m-np.median(m[c==v]),m)
    return t,m-np.median(m)
def tele(k):
    """times in BTJD"""
    s=SB[k];o={}
    try:
        a=asas(s)
        VV=json.load(open(D+'asasV.json')) if os.path.exists(D+'asasV.json') else {}
        if a and not(k in VV and (VV[k] is None or VV[k]<s.get('G',s.get('V'))-.35)): o['ASAS-3 V']=clean(np.asarray(a[0],float),np.asarray(a[1],float))
    except Exception as e: print('asas',e)
    f=D+f'sn/{k}.csv'
    if os.path.exists(f):
        R=[r for r in csv.DictReader(l for l in open(f) if not l.startswith('#')) if r['quality']=='0' and r['detected']=='1' and r['mag']]
        for b in 'Vg':
            r=[x for x in R if x['band']==b]
            if len(r)>60: o['ASAS-SN '+b]=clean(np.array([float(x['bjd']) for x in r])-2457000,np.array([float(x['mag']) for x in r]),[x['camera'] for x in r])
    f=D+f'gaia/{k}.csv'
    if os.path.exists(f):
        r=[x for x in csv.DictReader(open(f)) if x['g_mag'] and x['g_obs_time']]
        o['Gaia G']=clean(np.array([float(x['g_obs_time']) for x in r])+2455197.5-2457000,np.array([float(x['g_mag']) for x in r]))
    return o
def fitdepth(T,t,m,P,E0,sh0=0.,nh=2,rng=(.35,29)):
    """share of light lost at time t: s1*shape1 + s2*shape2 + slow wave; common shift searched. returns s, errors, shift, n in eclipse"""
    F=10**(-.4*m);best=None
    for sh in np.linspace(-rng[0],rng[0],rng[1])*T.half[0]+sh0:
        ph=((t-E0)/P-sh)%1;S=[]
        for i in(0,1):
            x=((ph-T.cen[i]+.5)%1-.5)/T.half[i];S.append(np.interp(x,T.x,T.E[i],left=0,right=0) if T.E[i] is not None else np.zeros(len(t)))
        X=[-S[0],-S[1],np.ones(len(t))]
        for h in range(1,nh+1): X+=[np.cos(2*np.pi*h*ph),np.sin(2*np.pi*h*ph)]
        X=np.array(X).T;w=np.ones(len(t))
        for it in range(4):
            c=np.linalg.lstsq(X*w[:,None],F*w,rcond=None)[0];r=F-X@c;sg=1.4826*np.median(abs(r-np.median(r)))+1e-6;w=1/np.sqrt(1+(r/sg/3)**2)
        q=np.sum(np.log1p((r/sg/3)**2))*4.5+len(t)*np.log(sg)
        if best is None or q<best[0]: best=(q,sh,c,sg,X,w,S)
    q,sh,c,sg,X,w,S=best;C=np.linalg.pinv((X*w[:,None]).T@(X*w[:,None]))*sg**2;return dict(s=(c[:2]/c[2]).tolist(),e=np.sqrt(np.diag(C)[:2]).tolist(),sh=float(sh),sg=float(sg),n=[int(np.sum(v>.3*max(v.max(),1e-9))) for v in S],q=float(q))
def lap(T,P0,O,ts,span=6e-5,n=241):
    O={a:b for a,b in O.items() if a!='ASAS-3 V'} or O   # the old light is noisy, it must not decide the lap
    """one lap of the pair for all telescopes"""
    E0=0;best=None
    for P in P0*(1+np.linspace(-span,span,n)):
        q=0
        for nm,(t,m) in O.items():
            # line the clock up at the TESS reference sector
            E=ts-(ts/T.Pr%1)*P;ph=((t-E)/P)%1;S=0
            for i in(0,1):
                if T.E[i] is None: continue
                x=((ph-T.cen[i]+.5)%1-.5)/T.half[i];S=S-np.interp(x,T.x,T.E[i],left=0,right=0)
            F=10**(-.4*m);X=np.c_[S,np.ones(len(t))];c=np.linalg.lstsq(X,F,rcond=None)[0];r=F-X@c;q+=len(t)*np.log(np.std(r)+1e-9)
        if best is None or q<best[0]: best=(q,P)
    return best[1]
EDG={'ASAS-3 V':[2000,2003.5,2006.5,2010.5],'ASAS-SN V':[2012,2016.5,2019],'ASAS-SN g':[2017.5,2020.5,2023,2025,2027.2],'Gaia G':[2014,2016.6,2018.4,2020.5]}
def run(k):
    T=Two(k);T.master();O=tele(k);P0=T.P;ts=np.median(T.d[T.ref][0]);P=lap(T,P0,O,ts,span=min(6e-5,1.5*T.half[0]*P0/3000/1),n=301);E=ts-(ts/T.Pr%1)*P;R=[]
    for nm,(t,m) in O.items():
        full=fitdepth(T,t,m,P,E);R.append(dict(tel=nm,yr=float(np.median(YR(t))),a=float(YR(t.min())),b=float(YR(t.max())),all=True,**full))
        y=YR(t)
        for a,b in zip(EDG[nm][:-1],EDG[nm][1:]):
            j=(y>=a)&(y<b)
            if j.sum()<40 and nm!='Gaia G' or j.sum()<15: continue
            f=fitdepth(T,t[j],m[j],P,E,full['sh'],rng=(.15,13));R.append(dict(tel=nm,yr=float(np.mean(y[j])),a=float(y[j].min()),b=float(y[j].max()),all=False,**f))
    return dict(key=k,P0=P0,P=float(P),dep=T.dep,rows=R)
if __name__=='__main__':
    K=sys.argv[1:];H={}
    for k in K:
        o=run(k);H[k]=o;print(k,'P0 %.6f P %.6f dep %.3f %.3f'%(o['P0'],o['P'],*o['dep']))
        for r in o['rows']: print('   ','ALL' if r['all'] else '   ','%-10s %.1f-%.1f'%(r['tel'],r['a'],r['b']),'s1 %.2f+-%.2f (n%d) s2 %.2f+-%.2f (n%d) shift %.3f noise %.4f'%(r['s'][0],r['e'][0],r['n'][0],r['s'][1],r['e'][1],r['n'][1],r['sh'],r['sg']))
    f=D+'hist.json';J=json.load(open(f)) if os.path.exists(f) else {};J.update(H);json.dump(J,open(f,'w'))
