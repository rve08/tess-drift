"""stretch and direction of each pair's own orbit from Gaia's single speeds, together with the place of the second eclipse; also a slow drift"""
from prep import *
from turn import solve,gap,PT
from scipy.optimize import least_squares
def rd(s,k):
    f=D+f'ep/{s}_{k}.csv'
    return list(csv.DictReader(open(f))) if os.path.exists(f) else []
def curve(t,P,T0,e,w):
    """T0 main eclipse (the star that is hidden at T0 is 'star 1'); returns speed shape cos(w+v)+e cos w of star 1, w its own direction"""
    # star 1 in eclipse: behind, w1+v=270 deg for the hidden star => for the pair convention of gap(): companion w+v=90
    nu0=np.pi/2-w;E0=2*np.arctan2(np.sqrt(1-e)*np.sin(nu0/2),np.sqrt(1+e)*np.cos(nu0/2));M0=E0-e*np.sin(E0);E=kep(M0+tau*(t-T0)/P,e);v=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return -(np.cos(w+v)+e*np.cos(w))
def eph(tic):
    o=EC[tic];T=[x for x in o['times'] if x['k']==0 and x['e']<.01];c=np.array([x['c'] for x in T],float);t=np.array([x['t'] for x in T]);q=np.polyfit(c,t,1);r=t-np.polyval(q,c);m=abs(r)<max(.002,5*1.4826*np.median(abs(r)));q=np.polyfit(c[m],t[m],1);return q[0],q[1]
if __name__=='__main__':
    O={}
    for k in TAB:
        s=ST[k]['gaia']['source_id'];A=[(g(r['obs_time_rv'])-1802.5,g(r['radial_velocity']),g(r['radial_velocity_error'])) for r in rd(s,'EPOCH_PARAMETERS_RVS_SINGLE') if r['rv_validity_flag']=='true'];A=np.array([a for a in A if np.all(np.isfinite(a)) and a[2]>0]).T;d=rd(s,'EPOCH_PARAMETERS_RVS_DOUBLE');P,T0=eph(k);f=(EC[k]['p'][1]-EC[k]['p'][0])%1;nd=len(d)
        if A.size==0 or A.shape[1]<8: print(k,'speeds',0 if A.size==0 else A.shape[1],'double',nd,list(d[0].keys())[:0] if d else '');continue
        t,v,er=A;best=None
        for es in np.linspace(-.8,.8,161):
            c=solve(f,es)
            if not np.isfinite(c): continue
            e=np.hypot(c,es);w=np.arctan2(es,c);sh=curve(t,P,T0,e,w)
            for drift in(0,1):
                X=np.c_[np.ones(len(t)),sh] if not drift else np.c_[np.ones(len(t)),sh,(t-t.mean())/1000]
                sg=3.;m=np.ones(len(t),bool)
                for _ in range(6): wt=1/np.hypot(er,sg);q=np.linalg.lstsq(X[m]*wt[m,None],v[m]*wt[m],rcond=None)[0];r=v-X@q;sg=max(.3,1.4826*np.median(abs(r[m])));m=abs(r)<6*np.hypot(sg,er)
                L=np.sum(np.minimum((r/1.)**2,1e4));
                if best is None or sg<best[0]: best=(sg,es,c,q.tolist(),drift,int(m.sum()))
        print(k,'P %.2f n %d speed range %.0f err %.1f'%(P,len(t),np.ptp(v),np.median(er)),'| esinw from speeds %.2f, from lengths %.2f, ecosw %.3f'%(best[1],shape(k)[3],best[2]),'K %.1f rms %.1f drift?'%(best[3][1],best[0]),best[4],[round(x,1) for x in best[3]],'double',nd,flush=True);O[k]=dict(es=best[1],ec=best[2],rms=best[0],K=best[3][1],n=len(t))
    json.dump(O,open(D+'rvorb.json','w'))
