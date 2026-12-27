from contact_pix import *
from scipy.optimize import brentq
g=next(csv.DictReader(open(d/'orbit.csv')))
keys=['period','eccentricity','t_periastron','arg_periastron','inclination','semi_major_axis','parallax']
ix=[10,9,11,6,8,5,2]
C=np.eye(12);C[np.tril_indices(12,-1)]=np.fromstring(g['correlations'][1:-1],sep=',')
C+=np.tril(C,-1).T
sg=np.array([float(g[k+'_error']) for k in keys]);a=np.array([float(g[k]) for k in keys])
cov=C[np.ix_(ix,ix)]*sg*sg[:,None]
def conjunction(a,u):
    p,e,tp,w,i,am,px=a
    v=np.deg2rad(u-w)
    E=2*np.arctan2(np.sqrt(1-e)*np.sin(v/2),np.sqrt(1+e)*np.cos(v/2))
    t=936.875+tp+p*(E-e*np.sin(E))/(2*np.pi)
    return t+np.rint((T-t)/p)*p
def motion(a,u,M):
    p,e,tp,w,i,am,px=a
    v=np.deg2rad(u-w)
    A=215.032*((p/365.25)**2*M)**(1/3)
    r=A*(1-e*e)/(1+e*np.cos(v))
    b=r*np.abs(np.cos(np.deg2rad(i)))
    speed=A*2*np.pi/p*(1+e*np.cos(v))/np.sqrt(1-e*e)
    return A,b,speed,np.hypot(.34375*speed,b)
def photo(m,c,b,p):return (m/(c+m)-b)*((p/365.25)**2*(m+c))**(1/3)
rng=np.random.default_rng(600)
s=rng.multivariate_normal(a,cov,200000).T
for u in [90,270]:
    print('full',u,conjunction(a,u),np.percentile(conjunction(s,u),[16,50,84]),motion(a,u,3.2))
k=np.argmin([abs(T-conjunction(a,u)) for u in [90,270]]);u=[90,270][k]
# condition on photometric period, conservative 0.015 d
c=cov[:,0]/(cov[0,0]+.015**2)
s+=c[:,None]*(154.73-s[0]+rng.normal(0,.015,s.shape[1]))
z=conjunction(s,u);ok=(abs(z-T)<.5)&(abs(s[4]-90)<1.25)
print('at measured P',np.percentile(z,[16,50,84]),'match',ok.sum())
for j in range(len(a)):print(keys[j],np.percentile(s[j,ok],[16,50,84]))
print('motion',np.percentile(motion(s[:,ok],u,3.2),[16,50,84],axis=1))
p,e,tp,w,i,am,px=a
for bias in [0,.06131678]:
    A=am/(px+bias)
    print('light orbit',A,'mass function',A**3/(p/365.25)**2, 'selected',np.percentile(s[5,ok]/(s[6,ok]+bias),[16,50,84]))
    for M in [1,1.3,1.6]:
        for b in [0,.10,.13]:
            m=brentq(lambda m:photo(m,M,b,p)-A,.05,12)
            print('tertiary beta mass, 1.4 prediction mas',M,b,round(m,3),round(photo(1.4,M,b,p)*(px+bias),4))
print('pair spacing',[(m,215.032*(m*(P/365.25)**2)**(1/3)) for m in [1.4,2.2]])
print('estimated luminosity and radius, logg mass')
for bc in [-.15,-.3]:
    MG=13.976925+5*np.log10((px+.06131678)/100)-.9577-2.5*np.log10(.87)
    L=10**(.4*(4.74-MG-bc));R=L**.5*(5772/5409.6)**2
    print(MG,L,R,10**(3.721-4.438)*R**2)
