"""tipping with the laws of gravity: the pair's axis goes round the axis of the outer orbit at a steady rate.
cos(tilt)(t) = cosI cos(io) - sinI sin(io) cos(phase + rate*(t-2021)). Gaia gives io, the outer lap and stretch, and with a third-star share the rate"""
from tilt import *
import tilt
from concurrent.futures import ProcessPoolExecutor
GO={}
for r in json.load(open(D+'g_orb.json')):
    if r['solution_type'].startswith('Orbital'): GO['G'+r['source_id']]={k:float(r[k]) if r.get(k) else np.nan for k in('period','eccentricity','eccentricity_error','inclination','inclination_error','semi_major_axis','semi_major_axis_error','parallax','pos_ascending_node')}
def rate0(k,P,share=.25,e=None):
    g=GO[k];e=g['eccentricity'] if e is None else e;return .75*2*np.pi*P/g['period']**2*share*(1-e*e)**-1.5*365.25     # radians a year, for cos I = 1
def ht(p,yr,k,P,sg):
    """p[3] mutual tilt I, p[4] phase at 2021, p[5] ln(third star's share of the weight / 0.25)"""
    io=np.radians(GO[k]['inclination'])*1.;I=p[3];w=rate0(k,P,.25*np.exp(p[5]))*np.cos(I);return sg*(np.cos(I)*np.cos(io)-np.sin(I)*np.sin(io)*np.cos(p[4]+w*(yr-2021)))
def run(a):
    k,sg=a;T,R,ck=data(k)
    for d in R: d['P']=ck['P0']
    P=ck['P0'];tilt.height=lambda p,yr:ht(p,yr,k,P,sg);q0=json.load(open(D+'tilt.json'))[k]
    def c(p):
        if not(0<p[3]<np.pi/2) or abs(p[5])>1.2: return 1e9
        return cost(p,R)+(p[5]/.35)**2
    rng=np.random.default_rng(3);res=[]
    for s in range(int(os.environ.get("NS",26))):
        x0=np.r_[np.array(q0['p'][:3])+rng.normal(0,.05,3),np.radians(rng.uniform(4,85)),rng.uniform(-np.pi,np.pi),rng.normal(0,.25)]
        # phase from the height wanted at 2021
        z=minimize(c,x0,method='Nelder-Mead',options=dict(maxiter=500,maxfev=700,xatol=1e-4,fatol=.1,initial_simplex=np.array([x0]+[x0+np.eye(6)[j]*[.1,.1,.1,.15,.5,.2][j] for j in range(6)])));res.append((z.fun,z.x))
    res.sort(key=lambda v:v[0]);out=[]
    for f,x in res[:4]:
        z=minimize(c,x,method='Nelder-Mead',options=dict(maxiter=3000,maxfev=4000,xatol=1e-5,fatol=.01));out.append((float(z.fun),z.x.tolist()))
    out.sort(key=lambda v:v[0]);return k,sg,out,q0['q'],P
def windows_(p,k,P,sg):
    r=np.exp(p[0])+np.exp(p[1]);yr=np.arange(1950,2100,.1);v=abs(ht(p,yr,k,P,sg))<r;o=[];a=None
    for y,b in zip(yr,v):
        if b and a is None: a=y
        if not b and a is not None: o.append((round(float(a),1),round(float(y),1)));a=None
    if a is not None: o.append((round(float(a),1),2100))
    return o
if __name__=='__main__':
    K=sys.argv[1:];J={}
    with ProcessPoolExecutor(2) as ex:
        for k,sg,out,q,P in ex.map(run,[(k,s) for k in K for s in(1,)]):
            for f,p in out[:2]:
                w=rate0(k,P,.25*np.exp(p[5]))*np.cos(p[3]);print(k,'sign %+d chi2 %.0f (free curve %.0f)'%(sg,f,q),'mutual tilt %.1f deg, round in %.0f yr, third share %.2f'%(np.degrees(p[3]),2*np.pi/w,.25*np.exp(p[5])),'r1 %.3f r2 %.3f'%tuple(np.exp(p[:2])),'tilt 2005/13/21/26:',np.round([np.degrees(np.arcsin(np.clip(ht(p,y,k,P,sg),-1,1))) for y in(2005,2013,2021,2026)],1),'eclipses',windows_(p,k,P,sg),flush=True)
            J.setdefault(k,[]).append(dict(sg=sg,sol=out,free=q,P=P))
    f=D+'prec.json';A=json.load(open(f)) if os.path.exists(f) else {};A.update(J);json.dump(A,open(f,'w'))
