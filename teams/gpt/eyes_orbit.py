import numpy as np,csv
from scipy.optimize import least_squares
r=list(csv.DictReader(open('../deepseek3/five_laps_times_466187603.csv')))
t,y,err=np.array([[float(z[n]) for n in ('t_ref','delay_s','err_s')] for z in r]).T
A=np.array([z['pair']=='A' for z in r])
T=np.array([z['instr']=='TESS' for z in r])
V=np.array([z['band']=='V' for z in r])
B=np.c_[np.ones(len(t)),(t-2500)/1000,T,V]
X=np.c_[A[:,None]*B,(~A)[:,None]*B]
def design(p):
    P,e,ph,q=p
    m=(t-3100)*2*np.pi/P+ph
    u=m+e*np.sin(m)
    for _ in range(10):u-=(u-e*np.sin(u)-m)/(1-e*np.cos(u))
    return np.c_[X,(np.cos(u)-e)*np.where(A,1,-q),np.sin(u)*np.sqrt(1-e*e)*np.where(A,1,-q)]
def solve(p,h):
    M=design(p)
    c=np.linalg.lstsq(M[h]/err[h,None],y[h]/err[h],rcond=None)[0]
    return (M@c-y)/err,c
def run(h,band,full=None):
    lo,hi=band
    starts=[[.5*(lo+hi),e,ph,1] for e in [.25,.72] for ph in np.arange(0,6,1.0)] if full is None else [full,[(lo+hi)/2,.5,0,1],[(lo+hi)/2,.6,3,1]]
    fit=min((least_squares(lambda p:solve(p,h)[0][h],s,bounds=([lo,0,-13,.25],[hi,.93,13,4]),max_nfev=140) for s in starts),key=lambda z:z.cost)
    z,c=solve(fit.x,h)
    mass=(np.linalg.norm(c[-2:])*(1+fit.x[3])/499.005)**3/(fit.x[0]/365.25)**2
    return fit.x,2*fit.cost,np.sum(z[~h]**2),mass
bands=[(2200,2820),(2820,3600)]
allrows=np.ones(len(t),bool)
f=[run(allrows,b) for b in bands]
scale=max(1,min(v[1] for v in f)/(len(y)-14))
print('N',len(t),'scale^2',scale,'baseline',np.linalg.lstsq(X/err[:,None],y/err,rcond=None)[1])
for z in f:print(z)
print('gap scaled',(f[1][1]-f[0][1])/scale)
for p in [2507.76,3160.5]:
    print('fixed',p,run(allrows,(p-.0001,p+.0001)))
season=np.floor((t+55)/365.25)
out=[]
for i in np.unique(season):
    h=season!=i
    g=[run(h,b,s[0]) for b,s in zip(bands,f)]
    out.append([i,sum(~h),g[0][0][0],g[1][0][0],(g[1][1]-g[0][1])/scale,g[0][2]/scale,g[1][2]/scale])
print('season n P1 P2 train_delta test1 test2',np.round(out,2),np.sum(out,0)[-2:])
np.savetxt('eyes_seasons.csv',out,delimiter=',',header='year_bin,n_held,period1,period2,delta_training,held_chi1,held_chi2')
for mask in [~T,~V]:
    for b in bands:print('no TESS' if np.all(mask==~T) else 'no V',run(mask,b)[:2])
