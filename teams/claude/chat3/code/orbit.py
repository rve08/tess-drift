"""chat3: own fit of TIC 32000625's outer orbit to GPT's eclipse times and the Gaia velocities.
Delays are seconds late relative to GPT's linear clock: T = p0 + PIN*N (primary), s0 + PIN*N (secondary), BTJD TDB."""
import csv,numpy as np
from scipy.optimize import least_squares
U='/mnt/user-data/uploads/tess-drift/teams/gpt/'
PIN,p0,s0=0.7017656920003161,1325.8056720471477,1326.1566866846551
d=[r for r in csv.DictReader(open(U+'r6_data.csv')) if r['channel']!='velocity' and r['channel'] in('primary','secondary')]
t,y,s=[np.array([float(r[k]) for r in d]) for k in('time_btjd','y','sigma')]
sec=np.array([r['channel']=='secondary' for r in d])*1.
v=list(csv.DictReader(open(U+'r5_rv_32000625.csv')))
tv,rv,ev=[np.array([float(r[k]) for r in v]) for k in('t','rv','err')];ev=np.hypot(ev,.94)
tm,TS=2679.413,1000.
def ecc(T,P,e,Tp):
    M=2*np.pi*(((T-Tp)/P+.5)%1-.5);E=M+e*np.sin(M)
    for _ in range(80):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def L(T,q):
    P,e,Tp,w=q;E=ecc(T,P,e,Tp)
    return (np.cos(E)-e)*np.sin(w)+np.sqrt(1-e*e)*np.sin(E)*np.cos(w)
def F(T,q):
    P,e,Tp,w=q;E=ecc(T,P,e,Tp);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return -(np.cos(nu+w)+e*np.cos(w))
def lin(D,Y,S):
    c=np.linalg.lstsq(D/S[:,None],Y/S,rcond=None)[0];return c,(Y-D@c)/S
def DT(T,q,sc):return np.c_[np.ones_like(T),(T-tm)/TS,sc,L(T,q)]
def fit(mode='joint',Y=None,V=None,q0=(750,.5,1953,.1),fix=None,lo=(300,0,None,-3.2),hi=(1600,.93,None,3.2)):
    Y=y if Y is None else Y;V=rv if V is None else V
    q0=np.array(q0,float);free=[i for i in range(4) if not(fix and i in fix)]
    lo=np.array([lo[0],lo[1],q0[2]-.55*q0[0],lo[3]]);hi=np.array([hi[0],hi[1],q0[2]+.55*q0[0],hi[3]])
    def f(z,full=False):
        q=q0.copy();q[free]=z;R=[];C=[]
        if mode!='rv':c,r=lin(DT(t,q,sec),Y,s);R.append(r);C.append(c)
        if mode!='time':c,r=lin(np.c_[np.ones_like(tv),F(tv,q)],V,ev);R.append(r);C.append(c)
        return (q,np.concatenate(R),C) if full else np.concatenate(R)
    o=least_squares(f,q0[free],bounds=(lo[free],hi[free]),x_scale=np.array([5,.05,20,.1])[free])
    q,R,C=f(o.x,True);return dict(q=q,chi2=float(R@R),C=C)
def delay(T,m,sc=0.):
    """total lateness against the linear clock, seconds"""
    T=np.atleast_1d(np.asarray(T,float));return DT(T,m['q'],np.full_like(T,sc))@m['C'][0]
def wave(T,m):T=np.atleast_1d(np.asarray(T,float));return m['C'][0][3]*L(T,m['q'])
