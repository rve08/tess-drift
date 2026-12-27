"""Cross-identification and conditional timing fits, separate from the blind search."""
from r3_gaia import *
from scipy.optimize import least_squares
from astropy.time import Time
field=read(folder/'fields.csv')
orb=read(folder/'nss_two_body_orbit.csv')
acc=read(folder/'nss_acceleration_astro.csv')
def dist(s,r):
    dx=(float(s['ra'])-float(r['ra']))*3600*np.cos(np.deg2rad(float(s['dec'])))
    dy=(float(s['dec'])-float(r['dec']))*3600
    return np.hypot(dx+float(r['pmra'] or 0)*.0175,dy+float(r['pmdec'] or 0)*.0175)
def match():
    out=[];outer={}
    for s in pilot:
        tic=s['tic']
        f=sorted(field,key=lambda r:dist(s,r))
        sid=f[0]['source_id']
        rows=[r for r in orb if r['source_id']==sid]
        a=[r['significance'] for r in acc if r['source_id']==sid]
        tag=' / '.join(r['solution_type']+' '+r['period'][:10] for r in rows)
        out.append(dict(tic=tic,source_id=sid,sep=dist(s,f[0]),next_sep=dist(s,f[1]),G=f[0]['phot_g_mean_mag'],solutions=tag,acc_sig=','.join(a)))
        for r in rows:
            if r['solution_type'] in ('Orbital','OrbitalPoorlyConstrained'):outer[tic]=r
    return out,outer
cross,outer=match()
def ephem(r):
    return float(r['period'])*(1-1.550519768e-8),float(r['eccentricity']),Time(2457936.875+float(r['t_periastron']),format='jd',scale='tcb').tdb.jd-2457000
def fit(tic,team='claude',kind='ps',seed=None,limits=None,fix_angle=None,omit82=False):
    d=[r for r in read('../'+team+'/times.csv') if r['tic']==tic and r['type'] in kind and not(omit82 and r['sector']=='82')]
    t,y,u=np.array([[float(r[k]) for r in d] for k in ['time_btjd','oc_seconds','err_seconds']])
    w=1/np.hypot(u,5)
    X=np.column_stack([np.ones(len(t)),(t-t.mean())/1000])
    if kind=='ps':X=np.column_stack([X,[r['type']=='s' for r in d]])
    def solve(A):
        c=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0]
        return (y-A@c)*w,c
    def design(q):
        p,e,epoch=q
        E=kepler(TAU*(t-epoch)/p,e)
        u,v=np.cos(E)-e,np.sin(E)*np.sqrt(1-e*e)
        if fix_angle is None:return np.column_stack([X,u,v])
        return np.column_stack([X,u*np.sin(fix_angle)+v*np.cos(fix_angle)])
    sig=np.zeros(4)
    if seed:
        def fun(q):return solve(design(q))[0]
        trials=[least_squares(fun,[seed,ee,t.mean()+ph*seed],bounds=([limits[0],0,-1e5],[limits[1],.85,1e5]),x_scale=[seed*.03,.1,seed*.1],max_nfev=160)
                for ee in [.15,.6,.82] for ph in np.arange(10)/10]
        q=min(trials,key=lambda s:s.cost).x
    else:q=ephem(outer[tic])
    A=design(q)
    z,c=solve(A)
    if fix_angle is None:
        K=np.hypot(*c[-2:]);ang=np.arctan2(*c[-2:])
        if seed:
            J=np.column_stack([*((design(q+step)-design(q-step))@c/(2*step.sum()) for step in np.diag([.0001,1e-6,.0001])),A])*w[:,None]
            cov=np.linalg.inv(J.T@J)
            g=c[-2:]/K
            sig=np.sqrt([*np.diag(cov)[:3],g@cov[-2:,-2:]@g])
    else:K=c[-1];ang=fix_angle
    return dict(tic=tic,team=team,kind=kind,omit82=omit82,model='free' if seed else ('Gaia_w' if fix_angle is not None else 'Gaia'),
      line=sum(solve(X)[0]**2),quad=sum(solve(np.column_stack([X,X[:,1]**2]))[0]**2),chi=z@z,dof=len(t)-len(c)-(3 if seed else 0),
      P=q[0],e=q[1],tp=q[2],K=K,omega=np.rad2deg(ang)%360,sigP=sig[0],sige=sig[1],sigt=sig[2],sigK=sig[3])
if __name__=='__main__':
    save('r3_cross.csv',cross)
    other=read('../claude/gaia_dr4_nss.csv')
    for r in other:
        match_rows=[s for s in orb if (s['source_id'],s['solution_type'])==(r['source_id'],r['solution_type'])]
        if match_rows:print('matched',r['source_id'],r['solution_type'],[k for k in r if r[k]!=match_rows[0][k]])
    print('total Claude rows',len(other))
    out=[]
    for tic in TICS:
        kind='p' if tic in TICS[1:3] else 'ps'
        if tic in outer:
            for team in ['claude','gpt']:
                for angle in [None,np.deg2rad(float(outer[tic]['arg_periastron']))]:
                    out.append(fit(tic,team,kind,fix_angle=angle))
            for primary in ([True,False] if tic=='256368884' else [False]):
                m=Model(tic,primary)
                p,e,tp=ephem(outer[tic])
                cost,res,K,ang,c=m.solve([m.span/p,e,(m.epoch-tp)/p],True)
                print('averaged',tic,primary,cost,len(res)-len(c),K,np.rad2deg(ang)%360)
        if tic=='256368884':out.append(fit(tic,'gpt','p',omit82=True))
        for seed,lo,hi in [[(322,300,350),(230,220,240)],[(710,620,800)],[(1161,1000,1300)],[(3900,2600,9600)],[(3900,2400,9600)],[(1650,1400,6000)],[],[]][TICS.index(tic)]:
            out.append(fit(tic,kind=kind,seed=seed,limits=(lo,hi)))
    save('r3_checks.csv',out)
