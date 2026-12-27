from dd_search import *
from astropy.time import Time
T,P=np.loadtxt('dd_box.txt')
def phase(t):return (t-T+P/2)%P-P/2
for name in ['gaia_epoch_phot','gaia_neighbor_epoch_phot']:
    r=read(name)
    print(name,len(r))
    t=Time(np.array([float(i['g_obs_time']) for i in r])+2455197.5,format='jd',scale='tcb').tdb.jd-2450000
    x=phase(t)
    for k in ['g','bp','rp']:
        f=np.array([float(i[k+'_flux'] or 'nan') for i in r])
        y=f/np.nanmedian(f[abs(x)>25])
        print(k,np.nanpercentile(y[abs(x)>25],[0,16,84,100]),np.round(np.c_[t,x,y][abs(x)<25],4))
ng=read('gaia_neighbours')
for n in ng:n['dist']=3600*np.hypot((float(n['ra'])-float(ng[0]['ra']))*.6115,float(n['dec'])-float(ng[0]['dec']))
for r in [5,16,25,30]:
    a=[10**(-.4*(float(n['phot_g_mean_mag'])-13.366)) for n in ng[1:] if n['dist']<=r and n['phot_g_mean_mag']]
    print(r,len(a),sum(a))
print(sorted((i['dist'],i['source_id'],i['phot_g_mean_mag']) for i in ng[1:])[:4])
a=read('gaia4_nss_two_body_orbit')[0]
pg,w,e,tp,i,par,am=[float(a[j]) for j in ('period','arg_periastron','eccentricity','t_periastron','inclination','parallax','semi_major_axis')]
t0=Time(2017.5,format='jyear',scale='tcb').tdb.jd-2450000+tp
print(t0,am/par,(am/par)**3/(pg/365.25)**2)
for z in [90,270]:
    v=np.deg2rad(z-w)
    E=2*np.arctan(np.tan(v/2)*np.sqrt((1-e)/(1+e)))
    tc=t0+pg*(E-e*np.sin(E))/(2*np.pi)
    print('conjunction',tc,phase(tc))
    for m in [2,3.5,5]:
        A=215.03*(m*(P/365.25)**2)**(1/3)
        R=A*(1-e*e)/(1+e*np.cos(v))
        speed=2*np.pi*A/P*(1+e*np.cos(v))/np.sqrt(1-e*e)
        print(m,A,R,abs(R*np.cos(np.deg2rad(i))),speed,13.5*speed)
print(Time(T+P*7+2450000,format='jd').iso)
