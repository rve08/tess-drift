import numpy as np,pickle
from j102 import *
T,V,W=loadt(),loadrv('1121970222222273280'),loadpos('1121970222222273280');o=pickle.load(open('j102.pkl','rb'))
rng=np.random.default_rng(3);R=[]
def pred(j,p,f,sg):
    # photocentre offset of the bright star (mas, east/north) relative to centre of mass at time t
    h=j.sol(j.lp(p),j.W[:,3],j.sp)[0]
    def at(t):
        X,Y,_=j.xy(np.atleast_1d(t),p);u=X*np.cos(p[3])-Y*np.sin(p[3]);v=X*np.sin(p[3])+Y*np.cos(p[3]);return u*h[6]+v*h[8],u*h[5]+v*h[7]
    ep=lambda y:(y-2016.0)*365.25+(2457389.0-2457000)     # year -> BTJD
    e1,n1=at(ep(2015.0));e0,n0=at(ep(1991.3));return h[3]+(e1-e0)[0]/23.7,h[4]+(n1-n0)[0]/23.7
for k in range(160):
    a,b,c=(rng.integers(0,len(x),len(x)) for x in(T,V,W)) if k else (np.arange(len(x)) for x in(T,V,W))
    if len(set(T[a][:,3]))<2:continue
    TT=T[a]+0;TT[:,1]+=0
    j=J(TT,V[b],W[c],jt=8,jv=.5,jp=.3);z=min((least_squares(j.res,x,x_scale=[.05,.05,100,.2],bounds=([7,0,-3e4,-20],[11,.93,3e4,20]),max_nfev=60) for x in(o['tv'],o['tp'])),key=lambda r:r.cost);p=z.x
    if j.phys(p)['ap_sini']<0:p=p.copy();p[3]+=np.pi
    f=j.phys(p);R.append([f[q] for q in('Pyr','e','i','ap_sini','a3_sini','m3','mp','size','plx','a_mas','gamma')]+list(f['pm'])+list(pred(j,p,f,1)))
    if k==0:print('best',np.round(R[0],2))
R=np.array(R);N='Pyr e i ap_sini a3_sini m3 mp size plx a_mas gamma pmE pmN tgasE tgasN'.split()
for n,c in zip(N,R.T):print(n,'%.2f'%c[0],'16/50/84:',np.round(np.nanpercentile(c,[16,50,84]),2),'2.5/97.5',np.round(np.nanpercentile(c,[2.5,97.5]),2))
print('measured TGAS (Tycho-2 1991 -> Gaia 2015): 48.74+-0.57, -9.16+-0.59; Gaia DR3 alone 47.26, -18.14; DR2 46.80, -19.72')
pickle.dump(R,open('b102.pkl','wb'))
