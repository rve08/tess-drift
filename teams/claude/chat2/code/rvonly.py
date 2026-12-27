# velocities alone: which outer orbits fit? (Gaia sees one slow star, no inner pair signal)
import csv,sys,numpy as np
from scipy.optimize import least_squares
T2=2*np.pi
def E_(M,e):
    E=M+e*np.sin(M)
    for _ in range(50):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def cs(t,P,e,tp):
    E=E_((T2*(t-tp)/P)%T2,e);f=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return np.cos(f),np.sin(f)
def load(t):
    a=[(float(x['obs_time_rv'])-1802.5,float(x['radial_velocity']),float(x['radial_velocity_error'])) for x in csv.DictReader(open(f'/home/claude/rv/pub/ep/{t}.csv')) if x['rv_validity_flag'].lower()=='true' and x['radial_velocity'] not in('','NaN')]
    return np.array(sorted(a)).T
if __name__=='__main__':
    for tic in sys.argv[1:]:
        t,y,s=load(tic);print('\n==',tic,'n',len(t),'span',round(np.ptp(t)))
        for jit in(0.,.5,1.):
            w=1/np.hypot(s,jit)
            def res(p,P,full=False):
                e=min(max(p[0],0),.95);c,sn=cs(t,P,e,p[1]);X=np.c_[np.ones_like(t),c,sn];q=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0];r=(y-X@q)*w;return (r,q) if full else r
            out=[]
            for P in np.r_[np.geomspace(200,1500,60),np.geomspace(1550,9000,45)]:
                b=None
                for e in(.05,.3,.6,.85):
                    for k in range(6):
                        try:r=least_squares(res,[e,t[0]+k*P/6],args=(P,),bounds=([0,-1e5],[.95,1e5]),x_scale=[.1,P*.05],max_nfev=60)
                        except Exception:continue
                        if b is None or r.cost<b[0]:b=(r.cost,r.x)
                r,q=res(b[1],P,True);out.append((2*b[0],P,b[1][0],b[1][1],q[0],np.hypot(q[1],q[2]),np.degrees(np.arctan2(-q[2],q[1]))%360))
            m=min(out);const=(((y-np.average(y,weights=w*w))*w)**2).sum()
            print(f'jitter {jit}: constant chi2 {const:.1f}; best',np.round(m,2),'; P with chi2 < best+4:',[round(o[1]) for o in out if o[0]<m[0]+4])
            if jit==(.5 if tic=='102929927' else 0.):
                for o in out[60::3]: print('   ',np.round(o,2))
