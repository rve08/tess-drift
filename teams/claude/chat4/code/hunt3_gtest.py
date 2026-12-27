# do the eclipse delays of my slice follow Gaia's published outer orbit? shape fixed, size free; compared with 1000 orbits of the same period and stretch but random timing and direction
import sys; sys.path.insert(0,'/home/claude/work/sp'); import numpy as np,csv; from split import outer
rng=np.random.default_rng(2); O=[]; seen=set()
for r in csv.DictReader(open('nss_hunt3.csv')):
    t=r['tic']
    if t in seen or not r['t_periastron'] or float(r['period'])<20*float(r['P_eclipse']) or float(r['significance'])<8: continue
    d=np.genfromtxt(f'/home/claude/work/hunt/out3/times/{t}.csv',delimiter=',',skip_header=1); d=np.atleast_2d(d); d=d[np.isfinite(d).all(1)]
    if len(d)<6: continue
    seen.add(t); x,y=d[:,1],d[:,2]; P,e=float(r['period']),float(r['eccentricity']); Tp=936.875+float(r['t_periastron']); w=np.radians(float(r['arg_periastron'] or 0)); A0=np.c_[np.ones(len(x)),(x-2700)/1000]
    def rms(Tp,w,full=False): A=np.c_[A0,outer(x,P,e,Tp,w)[1]]; c,*_=np.linalg.lstsq(A,y,rcond=None); s=np.sqrt(((y-A@c)**2).sum()/(len(x)-3)); return (s,c[2]) if full else s
    s0=np.sqrt(((y-A0@np.linalg.lstsq(A0,y,rcond=None)[0])**2).sum()/(len(x)-2)); s,a=rms(Tp,w,True); R=np.array([rms(Tp+rng.random()*P,rng.random()*6.283) for _ in range(1000)]); plx=float(r['parallax']); O.append(((R<=s).mean(),t,r['P_eclipse'],len(d),P,e,float(r['inclination']),float(r['significance']),s0,s,a,float(r['semi_major_axis'] or np.nan)/plx))
O.sort(); print('luck tic Pin n Pout e incl sig | scatter without, with Gaia orbit (s) | delay size s | light-centre orbit (AU)')
for o in O: print('%.3f %s %s n%d P%.0f e%.2f i%.0f sig%.0f | %.0f -> %.0f | %.0f | %.2f'%o)
csv.writer(open('gaia_orbits_hunt3.csv','w')).writerows([['share_of_random_orbits_as_good','tic','eclipse_period_d','sectors','gaia_period_d','gaia_e','gaia_inclination_deg','gaia_significance','scatter_without_orbit_s','scatter_with_orbit_s','delay_size_s','light_centre_orbit_au']]+[[('%.4g'%v if isinstance(v,float) else v) for v in o] for o in O])
