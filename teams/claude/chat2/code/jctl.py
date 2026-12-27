# joint orbit (timing + velocities, free ratio) for the right star, and the same with other stars' slow velocities
import sys,json,time;sys.argv=[sys.argv[0]]+sys.argv[1:];sys.path.insert(0,'/home/claude/rv/et')
from joint2 import *
from rvonly import load
tic=sys.argv[1];Ps=np.geomspace(1700,9000,14);T0=time.time()
def mk(which,rv=None,jt=20.,ks=1.,kt=1.):
    j=J(tic,js=.5,jt=jt,which=which)
    if rv: j.t,j.y,s=load(rv);j.w=1/np.hypot(s,.5)
    j.w=j.w*ks;j.we=j.we*kt;return j
t=scan(mk('t'),Ps);mt=min(t);kt=min(1,np.sqrt((len(mk('t').tt)-8)/mt[0]));print(tic,'timing alone',np.round(mt,2),'scale',round(kt,2),flush=True);out=[]
S=sorted(['102929927','280321964','350132371','417497545','468887783','332488398','76989773','138650903','27845677','291145873','233193944','418292424','353650675','312230566'],key=lambda x:x!=tic)
for o in S:
    v=scan(mk('v',o),Ps,es=(.05,.5),n=5);mv=min(v);n=len(load(o)[0]);ks=min(1,np.sqrt(max(n-6,3)/mv[0]));b=scan(mk('both',o,ks=ks,kt=kt),Ps);m=min(b);d=m[0]-mt[0]*kt**2-mv[0]*ks**2
    print(f'{o}{"  <- right star" if o==tic else ""}: extra chi2 for sharing one orbit {d:.1f} | P {m[1]:.0f} e {m[2]:.2f} A {m[5]:.0f} s ratio {m[6]:.2f} | vel alone P {mv[1]:.0f} chi2 {mv[0]:.0f} n {n} | {time.time()-T0:.0f} s',flush=True)
    if o==tic:
        for x in b: print('    chi2 %.1f P %.0f e %.2f tp %.0f om %.0f A %.0f s ratio %.2f | timing %.1f vel %.1f gamma %.1f'%x,flush=True)
