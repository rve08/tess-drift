"""clock of the pair against the orbit that Gaia measured from positions"""
import json,os,sys,numpy as np
from scipy.optimize import least_squares
D='/home/claude/rv/ob/';S={s['key']:s for s in json.load(open(D+'list.json'))};tau=2*np.pi
f=lambda v:float(v) if v not in('',None,'null') else np.nan
ORB={}
for r in json.load(open(D+'orb.json')): ORB.setdefault('G'+r['source_id'],[]).append(r)
SRC={'G'+r['source_id']:r for r in json.load(open(D+'src.json'))}
N12=['ra','dec','parallax','pmra','pmdec','semi_major_axis','arg_periastron','pos_ascending_node','inclination','eccentricity','period','t_periastron'];IX=[2,5,6,8,9,10,11]     # parallax, size, angle, tilt, stretch, lap, date
def gaia(k):
    r=next(x for x in ORB[k] if x['solution_type']==S[k]['type'] and abs(f(x['period'])-S[k]['lap3'])<1e-6*S[k]['lap3']+1e-3);m=np.array([f(r[n]) for n in N12]);e=np.array([f(r[n+'_error']) for n in N12]);C=np.eye(12);q=np.array([float(x) for x in r['correlations'].strip('()').split(',')]) if r.get('correlations') else np.array([])
    if len(q)>=66:
        j=0
        for b in range(1,12):
            for a in range(b): C[a,b]=C[b,a]=q[j];j+=1
    m,e,C=m[IX],e[IX],C[np.ix_(IX,IX)];m[0]-=f(SRC[k]['tentative_parallax_bias']) if SRC[k]['tentative_parallax_bias'] else 0.
    V=C*np.outer(e,e);w,U=np.linalg.eigh(C);A=np.diag(e)@U@np.diag(np.sqrt(np.clip(w,1e-9,None)));return m,A,r['solution_type']
def kep(M,e):
    M=np.asarray(M)%tau;E=M+e*np.sin(M)*(1+.5*e)
    for _ in range(12): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def delay(t,p):
    """light travel time of the pair in seconds if the light belongs to the pair alone. t in BTJD; Gaia dates count from JD 2457936.875 (epoch 2017.5)"""
    pl,a,w,i,e,P,Tp=p;e=min(max(e,0.),.97);E=kep(tau*(np.asarray(t)-(T0G+Tp))/P,e);w=np.radians(w);K=a/pl*np.sin(np.radians(i))*499.005
    return K*(np.sin(w)*(np.cos(E)-e)+np.cos(w)*np.sqrt(1-e*e)*np.sin(E))
T0G=2457936.875-2457000
def tess(k,O,floor=4.):
    """times: list of (t, oc seconds, err, eclipse 0/1, tag)"""
    o=O[k];P=o['P'];ref=next((r for r in o['rows'] if f"{r['sector']}{r['src']}"==o['ref']),None);L=[]
    if not ref or not ref.get('e1'): return P,[]
    y0=ref['e1']['oc'];d=(o['cen'][1]-o['cen'][0])*P*86400;Ps=P*86400;eq=o['dep'][1]>.75*o['dep'][0]
    for r in o['rows']:
        q=[r.get('e1'),r.get('e2')];ok=[z is not None and z['s']>.2 and z['eoc']<200 and z['nc']>=1 and z['ne']>=6 for z in q]
        if not any(ok): continue
        y=[(z['oc']-y0+Ps/2)%Ps-Ps/2 if o_ else np.nan for z,o_ in zip(q,ok)];z0=np.nanmean(y)
        if eq and abs(z0)>Ps/4:       # eclipses swapped
            s_=[(z['oc']-y0+(d if j else -d)+Ps/2)%Ps-Ps/2 if False else np.nan for j,z in enumerate(q)];w=[(y[1]+d+Ps/2)%Ps-Ps/2 if ok[1] else np.nan,(y[0]-d+Ps/2)%Ps-Ps/2 if ok[0] else np.nan];q=[q[1],q[0]];ok=ok[::-1];y=w
        for j in(0,1):
            if ok[j] and np.isfinite(y[j]): L.append((q[j]['t'],y[j],np.hypot(q[j]['eoc'],floor),j,f"T{r['sector']}{r['src']}"))
    return P,L
W2={}
def solve(t,y,e,ec,k,kind='1',extra=None,use=True,q0=None,lapw=None,m=None,A=None):
    """kind 1: Gaia's clock; 2: plus bend; 3: plus round wave with lap lapw; 0: no clock at all"""
    if m is None: m,A,_=gaia(k)
    tm=t.mean();x=(t-tm)/1000
    B=[np.ones(len(t)),x]
    dv=np.where(ec==1,.5,np.where(ec==0,-.5,W2.get(k,0.)))      # second minus main; old light: by the share of the second eclipse in it
    if (ec==1).sum()>=1: B.append(dv)
    if (ec==1).sum()>=3 and np.ptp(t[ec==1])>500: B.append(dv*x)
    if kind=='2': B.append(x*x)
    if kind=='3': B+= [np.sin(tau*t/lapw),np.cos(tau*t/lapw)]
    B=np.array(B).T
    def lin(q):
        p=m+A@q;X=np.c_[B,delay(t,p)] if kind!='0' else B;c,*_=np.linalg.lstsq(X/e[:,None],y/e,rcond=None);return X,c
    def res(q): X,c=lin(q);return np.r_[(y-X@c)/e,q]
    if kind=='0': X,c=lin(np.zeros(7));r=(y-X@c)/e;return dict(q=np.zeros(7),c=c,X=X,chi=float(r@r),pen=0.,r=r*e,nk=X.shape[1])
    best=None
    for s0 in ([q0] if q0 is not None else [np.zeros(7)]):
        z=least_squares(res,s0,method='trf',max_nfev=60);
        if best is None or z.cost<best.cost: best=z
    q=best.x;X,c=lin(q);r=y-X@c;J=best.jac;Cv=None
    return dict(q=q,c=c,X=X,chi=float(np.sum((r/e)**2)+q@q),pen=float(q@q),r=r,nk=X.shape[1])
def s_err(t,y,e,ec,k,Z,scale=1.,kind='1',lapw=None):
    """error of s with Gaia's own errors in it: profile"""
    m,A,_=gaia(k);s0=Z['c'][-1];H=1e-3
    # linearize: columns of the basis + derivative with respect to q (prior 1)
    X=Z['X'];q=Z['q'];cols=[X/e[:,None]/scale];dq=[]
    for j in range(7):
        d=np.zeros(7);d[j]=.02;dq.append(s0*(delay(t,m+A@(q+d))-delay(t,m+A@(q-d)))/.04/e/scale)
    M=np.c_[cols[0],np.array(dq).T];M=np.r_[M,np.c_[np.zeros((7,X.shape[1])),np.eye(7)]];C=np.linalg.pinv(M.T@M);return float(np.sqrt(C[X.shape[1]-1,X.shape[1]-1]))
