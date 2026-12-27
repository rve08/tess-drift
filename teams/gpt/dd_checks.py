from dd_models import *
from pathlib import Path
import csv
from astropy.timeseries import LombScargle
from dd_search import read
for f in Path('cache/dd').glob('*PHOTOMETRY.csv'):
    r=list(csv.DictReader(open(f)))
    g=np.array([float(i['g_flux'] or 'nan') for i in r])
    u=np.array([float(i['g_obs_time'] or 'nan') for i in r])+5197.5
    x=(u-T+P/2)%P-P/2
    print(f,len(g),np.c_[x,g/np.nanmedian(g)][abs(x)<14])
a=read('gaia4_nss_two_body_orbit')[0]
pg,w,e,tp,i,par,am=[float(a[j]) for j in ('period','arg_periastron','eccentricity','t_periastron','inclination','parallax','semi_major_axis')]
r=[j for j in csv.DictReader(open(next(Path('cache/dd').glob('*SINGLE.csv')))) if j['rv_validity_flag']=='true']
u,rv,er=np.array([[float(j[q]) for q in ['obs_time_rv','radial_velocity','radial_velocity_error']] for j in r]).T
m=(u+5197.5-7936.875-tp)*2*np.pi/pg
E=m.copy()
for _ in range(10):E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
v=2*np.arctan(np.tan(E/2)*np.sqrt((1+e)/(1-e)))
fac=np.cos(v+np.deg2rad(w))+e*np.cos(np.deg2rad(w))
K=10879.7*am/par/pg/np.sqrt(1-e*e)
for cut in [1e4,12,8]:
    j=er<cut
    for noise in [0,5]:
        wt=1/np.hypot(er[j],noise)
        M=wt[:,None]*np.c_[fac[j],np.ones(sum(j))]
        sol=np.linalg.lstsq(M,rv[j]*wt,rcond=None)[0]
        print('RV',sum(j),noise,'Kpred',K,sol,np.sqrt(np.diag(np.linalg.inv(M.T@M))),np.sum((M@sol-rv[j]*wt)**2))
h=abs(d)>30
ls=LombScargle(t[h],y[h])
f,p=ls.autopower(minimum_frequency=1/1500,maximum_frequency=2)
print('extra',1/f[np.argmax(p)],max(p),ls.power(1/P),ls.power(.03901529649))
z=read('gaia4_vari_eclipsing_binary')[0]
for j in [1,2]:
    ph=((t-5197.5-float(z['reference_time']))*float(z['frequency'])-float(z['derived_primary_ecl_phase' if j==1 else 'derived_secondary_ecl_phase'])+.5)%1-.5
    h1=abs(ph)<float(z['geom_model_gaussian%d_sigma'%j])
    print('Gaia short',j,sum(h1),np.median(y[h1]),sum(h1&(y<.85)))
f0=np.load('dd_fits.npz')['strip']
for window in [10,14,20]:
    ph=(t-T)%P
    print('opposite',window,[(sum(s),np.median(y[s]),min(y[s])) for s in [abs(ph-P/2)<window,abs(ph-(P-213.65))<window]])
print('jackknife')
def refit(mask):
    return least_squares(lambda p:((model('strip',p)-y)/sig)[mask],f0).x
out=[]
for j in range(7):
    f=refit(k!=j)
    out.append([f[1],f[0]+4*f[1]])
print(np.std(out,axis=0)*np.sqrt(6))
for j in [k>=0,b==0,k<6,k>=2]:
    f=refit(j)
    print(f,T+7*P+f[0]+4*f[1])
# More flexible tail normalisation, constrained ellipse and event-depth nuisance
for key in ['tail+','tail-','disc','opaque','strip','tailsat+','outer','giant']:
    n='disc' if key=='opaque' else key
    p=np.load('dd_fits.npz')[n]
    lo=[-22,-1.3,.9,.03]; hi=[22,1.3,1.1,1]
    if n=='disc':
        lo+=[8,.05,0];hi+=[24,4,5]
        hi[4]=16
        if key=='opaque':lo[3]=.999999
        p[3:]=[.9999999,14,.45,.6]
    elif n.startswith('tail'):
        lo+=[.5,.4];hi+=[16,65]
        if len(p)==7:lo+=[.1];hi+=[500]
        else:hi[3]=100
    elif n=='giant':lo+=[.1,0,.2];hi+=[30,34,30]
    else:lo+=[4,.25];hi+=[25,15]
    for event in [False,True]:
        if event:
            if key=='opaque':continue
            lo+=[.01]*6;hi+=[hi[3]]*6;p=np.r_[p,[p[3]]*6]
        def fun(q):
            a=model(n,q[:-6] if event else q)
            if event:a=q[2]+(a-q[2])*np.r_[q[3],q[-6:]][np.minimum(6,k.astype(int))]/q[3]
            return (a-y)/sig
        g=least_squares(fun,p,bounds=(lo,hi),max_nfev=300,diff_step=1e-5)
        p=g.x
        print(key,event,round(g.cost*2+(len(p)-(key=='opaque'))*np.log(len(t)),2),p.round(4))
