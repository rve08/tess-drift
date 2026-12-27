# Outer orbits from Gaia DR4 single velocities only. Eclipse timing is NOT used here.
# RULES (fixed 2026-12-24 before running on any star except 32000625):
#  use stars with >=14 valid velocities spanning >=700 d. Null: constant + inner-orbit sine/cosine, extra scatter fitted.
#  Search 40-2500 d, circular and eccentric (e<=0.8). Statistic S = drop in weighted chi2 with scatter fixed at the null value... see stat().
#  False alarm: shuffle null residuals over dates 400x, full search each time (circular+eccentric grid). LEAD = p<=0.005.
import csv,glob,os,sys,json,numpy as np
from astropy.time import Time
from multiprocessing import Pool
P0={r['tic']:float(r['period_d']) for r in csv.DictReader(open('data/all_eligible.csv'))}
def load(tic):
    f=f'data/rvs/{tic}.csv'
    if not os.path.exists(f) or not os.path.getsize(f):return None
    R=[r for r in csv.DictReader(open(f)) if r['rv_validity_flag'].lower()=='true' and r['radial_velocity'] and r['radial_velocity_error']]
    if not R:return None
    a=np.array([[float(r[k]) for k in('obs_time_rv','radial_velocity','radial_velocity_error')] for r in R]);a=a[np.isfinite(a).all(1)];a=a[np.argsort(a[:,0])]
    return Time(a[:,0]+2455197.5,format='jd',scale='tcb').tdb.jd-2457000,a[:,1],a[:,2]
def scatter(D,v,e):
    g=np.r_[0,np.geomspace(.1,150,90)];best=None
    for s in g:
        w=1/np.hypot(e,s);A=D*w[:,None];c=np.linalg.lstsq(A,v*w,rcond=None)[0];r=v-D@c;L=(r*w)@(r*w)-2*np.log(w).sum()
        if best is None or L<best[0]:best=(L,s,r)
    return best
def grid(t):
    T=np.ptp(t);f=np.arange(1/2500,1/40,.2/T);o=[]
    for e,ph in [(0,[0])]+[(e,np.arange(0,1,.1)) for e in(.35,.65)]:
        for p in ph:
            M=2*np.pi*((np.outer(f,t-t[0])-p)%1);E=M+e*np.sin(M)
            for _ in range(12):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
            d=1-e*np.cos(E);o.append(np.stack([np.cos(E)/d,np.sin(E)/d],-1))
    return f,np.stack(o)          # models, freqs, epochs, 2
def prep(D,t,w):
    Q=np.linalg.qr(D*w[:,None])[0];f,G=grid(t);A=G*w[:,None];A=A-np.einsum('ij,mfjk->mfik',Q@Q.T,A)
    a=A[...,0];n=np.sqrt((a*a).sum(-1,keepdims=True))+1e-9;a=a/n;b=A[...,1];b=b-(a*b).sum(-1,keepdims=True)*a;m=np.sqrt((b*b).sum(-1,keepdims=True));b=np.where(m>1e-3,b/(m+1e-12),0)
    return Q,f,a.reshape(-1,len(t)),b.reshape(-1,len(t))
def one(tic):
    d=load(tic)
    if d is None:return dict(tic=tic,n=0)
    t,v,e=d;o=dict(tic=tic,n=len(t),span=round(float(np.ptp(t))) if len(t) else 0,P_in=P0[tic])
    if len(t)<14 or np.ptp(t)<700:return o
    x=2*np.pi*t/P0[tic];D=np.c_[np.ones_like(t),np.cos(x),np.sin(x)];_,s,r=scatter(D,v,e);w=1/np.hypot(e,s)
    Q,f,a,b=prep(D,t,w);y=v*w;y-=Q@(Q.T@y);pw=(a@y)**2+(b@y)**2;k=int(pw.argmax());S=float(pw[k]/(y@y));rng=np.random.default_rng(int(tic)%2**32)
    N=[]
    z=r*w;Y=np.stack([z[rng.permutation(len(z))] for _ in range(400)],1);Y-=Q@(Q.T@Y);X=(a@Y)**2+(b@Y)**2;N=X.max(0)/(Y*Y).sum(0)
    fi=k%len(f);P=1/f[fi];o.update(P=round(float(P),1),ecc=[0,.35,.65][0 if k<len(f) else 1+(k//len(f)-1)//10],S=round(S,3),p=round((1+int((N>=S).sum()))/401,4),jit=round(float(s),1),jit_out=round(float(np.sqrt(max(0,(1-S)))*np.std(r)),2),med_err=round(float(np.median(e)),2),S99=round(float(np.quantile(N,.99)),3))
    return o
if __name__=='__main__':
    T=sys.argv[1:] or sorted(P0)
    with Pool(2) as p:R=p.map(one,T,chunksize=1)
    if sys.argv[1:]:
        for r in R:print(r)
    else:json.dump(R,open('data/rvs_search.json','w'));print(len(R),'searched',sum('p' in r for r in R),'leads',sum(r.get('p',1)<=.005 for r in R))
