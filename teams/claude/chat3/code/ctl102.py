# wrong-star control: eclipse times and velocities of TIC 102929927 with positions of other stars, and times + positions with velocities of other stars
import numpy as np,json,glob,os
from j102 import *
T,V,W=loadt(),loadrv('1121970222222273280'),loadpos('1121970222222273280');I=json.load(open('ids13.json'))
S0=[7.3,8.0]+[7.6,8.4,8.8]
def f(T,V,W,jp,jv):
    j=J(T,V,W,jt=8,jv=jv,jp=jp);return j,j.fit('tvp',Ps=np.geomspace(3300,7000,4),es=(.15,),nT=4)
import sys
rows=[]
for tic,r in [('102929927 itself',dict(source_id='1121970222222273280'))]+list(I.items()):
    s=r['source_id']
    if not(os.path.exists(f'{s}_EPOCH_ASTROMETRY.csv') and os.path.exists(f'{s}_EPOCH_PARAMETERS_RVS_SINGLE.csv')):print(tic,'missing');continue
    W2,V2=loadpos(s),loadrv(s)
    # positions swapped
    A=np.c_[np.sin(W2[:,1]),np.cos(W2[:,1]),W2[:,2],W2[:,0]*np.sin(W2[:,1])/1e3,W2[:,0]*np.cos(W2[:,1])/1e3];l=np.std(W2[:,3]-A@np.linalg.lstsq(A,W2[:,3],rcond=None)[0])
    j,b=f(T,V,W2,.3,.5);r3=[np.sqrt(np.mean(j.res(b.x,k)**2)) for k in 'tvp'];p=j.phys(b.x)
    o=f'{tic:18s} positions: rms t/v/p {r3[0]:.2f} {r3[1]:.2f} {r3[2]:.2f} no-orbit scatter {l:.2f} mas size {p["size"]:.2f} skew {p["skew"]:.2f} plx {p["plx"]:.1f}'
    if len(V2)>=10:
        j,b=f(T,V2,W,.3,.5);r3=[np.sqrt(np.mean(j.res(b.x,k)**2)) for k in 'tvp'];p=j.phys(b.x);o+=f' | velocities ({len(V2)}): {r3[0]:.2f} {r3[1]:.2f} {r3[2]:.2f} size {p["size"]:.2f} (velocity scatter {V2[:,1].std():.1f})'
    print(o,flush=True)
