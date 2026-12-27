# TIC 32000625: joint orbit from MY eclipse times + Gaia DR4 velocities. Written without using gpt's r6 code.
import csv,json,numpy as np
from scipy.optimize import least_squares
U='/mnt/user-data/outputs/tess-drift/review/timings_32000625.csv'
T=list(csv.DictReader(open(U)));V=list(csv.DictReader(open('/mnt/user-data/uploads/tess-drift/teams/gpt/r5_rv_32000625.csv')))
tt,oc,oe=[np.array([float(r[k]) for r in T]) for k in('time_btjd','oc_seconds','err_seconds')]
sec=np.array([r['eclipse_type']=='s' for r in T]);ffi=np.array([r['source']!='120s' for r in T])
tv,v,ve=[np.array([float(r[k]) for r in V]) for k in('t','rv','err')]
def kep(t,P,e,Tp):
    M=2*np.pi*(((t-Tp)/P+.5)%1-.5);E=M+e*np.sin(M)
    for _ in range(60):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def parts(q):
    P,e,Tp,w=q;E=kep(tt,P,e,Tp);b=np.sqrt(1-e*e)
    L=(np.cos(E)-e)*np.sin(w)+b*np.sin(E)*np.cos(w)
    E=kep(tv,P,e,Tp);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return L,-(np.cos(nu+w)+e*np.cos(w))
def fit(mode,j,o=oc,vv=v,q0=(750,.5,1953,.1),mt=None,mv=None,ffioff=False):
    mt=np.ones(len(tt),bool) if mt is None else mt;mv=np.ones(len(tv),bool) if mv is None else mv
    st=np.hypot(oe,np.where(sec,j[1],j[0]));sv=np.hypot(ve,j[2]);x=(tt-tt.mean())/1000
    def r(q,full=False):
        L,F=parts(q);R=[];C=[]
        if mode!='rv':
            D=[np.ones_like(x),x,sec*1.,L]+([ffi*1.] if ffioff else []);D=(np.c_[tuple(D)]/st[:,None])[mt];y=(o/st)[mt];c=np.linalg.lstsq(D,y,rcond=None)[0];R.append(y-D@c);C.append(c)
        if mode!='time':
            D=(np.c_[np.ones_like(tv),F]/sv[:,None])[mv];y=(vv/sv)[mv];c=np.linalg.lstsq(D,y,rcond=None)[0];R.append(y-D@c);C.append(c)
        return (np.concatenate(R),C) if full else np.concatenate(R)
    s=least_squares(r,q0,bounds=([600,0,q0[2]-380,-3.2],[940,.9,q0[2]+380,3.2]),x_scale=[5,.1,30,.2]);R,C=r(s.x,True)
    return s.x,2*s.cost,C,R
def phys(q,C):
    P,e,_,w=q;A=C[0][3];K=C[1][1];Ka=2*np.pi*299792.458*A/(P*86400*np.sqrt(1-e*e));f=(A/499.0048)**3/(P/365.2569)**2;r=K/Ka
    return A*np.sqrt(1-(e*np.cos(w))**2),Ka,K,f*(1+r)**2
if __name__=='__main__':
    j=[15.,10.,1.5]
    for _ in range(15):
        q,c,C,R=fit('joint',j)
        L,F=parts(q);x=(tt-tt.mean())/1000;rt=oc-np.c_[np.ones_like(x),x,sec*1.,L]@C[0];rv=v-np.c_[np.ones_like(tv),F]@C[1]
        for k,(r,e) in enumerate([(rt[~sec],oe[~sec]),(rt[sec],oe[sec]),(rv,ve)]):
            g=np.linspace(0,60 if k<2 else 8,2401);S=e[None]**2+g[:,None]**2;j[k]=g[np.argmin((np.log(S)+r**2/S).sum(1))]
    print('extra scatter p,s,rv',np.round(j,2),'n',len(tt),len(tv))
    a={m:fit(m,j) for m in('joint','time','rv')}
    for m,s in a.items():print(m,np.round(s[0],3),'w deg %.1f'%np.degrees(s[0][3]),'chi2 %.1f'%s[1])
    print('phys delay-amp,Kab,Kc,Mmin',np.round(phys(q,C),3));d=a['joint'][1]-a['time'][1]-a['rv'][1];print('cost of sharing',round(d,2))
    L,F=parts(q);mo=oc-rt;mv=v-rv;st=np.hypot(oe,np.where(sec,j[1],j[0]));sv=np.hypot(ve,j[2]);rng=np.random.default_rng(1);B=[];D=[]
    for i in range(600):
        o=mo+rng.normal(size=len(tt))*st;w=mv+rng.normal(size=len(tv))*sv
        s=fit('joint',j,o,w,q);B.append([*s[0],*phys(s[0],s[2])]);D.append(s[1]-fit('time',j,o,w,q)[1]-fit('rv',j,o,w,q)[1])
    for n,p in zip('P e Tp w amp Kab Kc Mmin'.split(),np.percentile(B,[2.5,16,50,84,97.5],0).T):print(n,np.round(p,3))
    print('p(shared orbit)',np.mean(np.array(D)>=d))
    for n,k in [('drop most negative rv',dict(mv=v>v.min())),('no ffi',dict(mt=~ffi)),('ffi offset',dict(ffioff=True)),('primary',dict(mt=~sec)),('secondary',dict(mt=sec))]:
        s=fit('joint',j,q0=q,**k);print(n,np.round(s[0][:2],3),'Mmin %.2f'%phys(s[0],s[2])[3])
    json.dump(dict(q=list(q),j=j),open('data/joint.json','w'))
