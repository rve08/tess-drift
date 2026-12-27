"""pair orbits from Gaia's single speeds, one or two sets of lines, tied to the eclipse clock and the place of the second eclipse"""
from rvorb import *
def fit1(t,v,er,sh,drift):
    X=np.c_[np.ones(len(t)),sh] if not drift else np.c_[np.ones(len(t)),sh,(t-t.mean())/1000]
    q=None;m=np.ones(len(t),bool);sg=5.
    for _ in range(10):
        wt=1/np.hypot(er,sg);q=np.linalg.lstsq(X[m]*wt[m,None],v[m]*wt[m],rcond=None)[0];r=v-X@q;sg=max(.4,1.4826*np.median(abs(r[m])));m=abs(r)<5*np.hypot(sg,er)
    return q,r,sg
def huber(r,s,c=3): z=abs(r/s);return np.sum(np.where(z<c,z*z,2*c*z-c*c))
def single(t,v,er,sh_of,ES):
    R=[]
    for es in ES:
        sh=sh_of(es)
        if sh is None: R.append((es,np.inf,None));continue
        q,r,sg=fit1(t,v,er,sh,False);R.append((es,r,q,sg))
    s0=min(x[3] for x in R if x[1] is not np.inf);C=np.array([huber(x[1],np.hypot(er,s0)) if x[1] is not np.inf else np.inf for x in R]);return R,C,s0
def double(t,a,b,ea,eb,sh_of,ES):
    """two sets of lines; which line belongs to which star is chosen per visit"""
    out=[]
    for es in ES:
        sh=sh_of(es)
        if sh is None: out.append((np.inf,None));continue
        best=(np.inf,None)
        for K1,K2 in((60,60),(40,80),(80,40),(100,100),(-60,-60),(-40,-80),(-80,-40),(-100,-100)):
            g0=np.median((a+b)/2);q=np.array([g0,K1,K2],float);sg=8.
            for _ in range(12):
                m1,m2=q[0]+q[1]*sh,q[0]-q[2]*sh;d0=np.minimum(abs(a-m1),50)+np.minimum(abs(b-m2),50);d1=np.minimum(abs(b-m1),50)+np.minimum(abs(a-m2),50);sw=d1<d0;v1,v2=np.where(sw,b,a),np.where(sw,a,b);e1,e2=np.where(sw,eb,ea),np.where(sw,ea,eb)
                X=np.r_[np.c_[np.ones(len(t)),sh,0*sh],np.c_[np.ones(len(t)),0*sh,-sh]];y=np.r_[v1,v2];e=np.r_[e1,e2];r=y-X@q;w=1/np.hypot(e,sg);w=w*np.sqrt(1/np.maximum(1,abs(r)*w/2));
                q=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0];r=y-X@q;sg=np.clip(1.4826*np.median(abs(r)),.7,30)
            c=np.sum(np.minimum(abs(r),40))
            if c<best[0]: best=(c,(q,r,e,sg,sw))
        out.append(best)
    s0=min(x[1][3] for x in out if x[1] is not None);C=np.array([huber(x[1][1],np.hypot(x[1][2],s0)) if x[1] is not None else np.inf for x in out]);return out,C,s0
if __name__=='__main__':
    O={};ES=np.round(np.arange(-.8,.801,.01),3)
    for k in TAB:
        s=ST[k]['gaia']['source_id'];P,T0=eph(k);f=(EC[k]['p'][1]-EC[k]['p'][0])%1
        def sh_of(es,cache={}):
            c=solve(f,es)
            return None if not np.isfinite(c) else curve(sh_of.t,P,T0,np.hypot(c,es),np.arctan2(es,c))
        A=[(g(r['obs_time_rv'])-1802.5,g(r['radial_velocity']),g(r['radial_velocity_error'])) for r in rd(s,'EPOCH_PARAMETERS_RVS_SINGLE') if r['rv_validity_flag']=='true'];A=np.array([a for a in A if np.all(np.isfinite(a)) and a[2]>0]).T
        B=[(g(r['obs_time_rv'])-1802.5,g(r['radial_velocity_primary']),g(r['radial_velocity_secondary']),g(r['radial_velocity_primary_error']),g(r['radial_velocity_secondary_error'])) for r in rd(s,'EPOCH_PARAMETERS_RVS_DOUBLE') if r['rv_validity_flag_primary']=='true' and r['rv_validity_flag_secondary']=='true'];B=np.array([b for b in B if np.all(np.isfinite(b)) and abs(b[1])<400 and abs(b[2])<400]).T
        n1=0 if A.size==0 else A.shape[1];n2=0 if B.size==0 else B.shape[1];r={}
        if n2>=6 and n2>=.5*n1:
            t,a,b,ea,eb=B;sh_of.t=t;out,C,s0=double(t,a,b,ea,eb,sh_of,ES);i=int(np.argmin(C));q,res,_,sg,sw=out[i][1];c=solve(f,ES[i]);e=np.hypot(c,ES[i]);j=np.where(C<C[i]+4)[0];K1,K2=q[1],q[2]
            M=lambda K1,K2:1.0361e-7*(1-e*e)**1.5*(abs(K1)+abs(K2))**2*np.array([abs(K2),abs(K1)])*P
            r=dict(kind='two',n=n2,es=float(ES[i]),lo=float(ES[j[0]]),hi=float(ES[j[-1]]),ec=float(c),K1=float(K1),K2=float(K2),g=float(q[0]),sg=float(s0),m=M(K1,K2).tolist(),good=bool(K1*K2>0 and s0<12))
        elif n1>=9:
            t,v,er=A;sh_of.t=t;R,C,s0=single(t,v,er,sh_of,ES);i=int(np.argmin(C));c=solve(f,ES[i]);j=np.where(C<C[i]+4)[0];q=R[i][2];q2,_,sg2=fit1(t,v,er,sh_of(ES[i]),True)
            r=dict(kind='one',n=n1,es=float(ES[i]),lo=float(ES[j[0]]),hi=float(ES[j[-1]]),ec=float(c),K1=float(q[1]),g=float(q[0]),sg=float(s0),drift=float(q2[2]),good=bool(abs(q[1])>4*s0))
        if r: O[k]=r
        print(k,'P %.2f'%P,'lengths %.2f'%shape(k)[3],{a:(round(b,2) if isinstance(b,float) else np.round(b,2).tolist() if isinstance(b,list) else b) for a,b in r.items()},'n1 %d n2 %d'%(n1,n2),flush=True)
    json.dump(O,open(D+'rvorb.json','w'))
