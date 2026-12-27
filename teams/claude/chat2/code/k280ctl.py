# price of one shared orbit, right star against wrong stars
import sys;sys.path.insert(0,'/home/claude/rv/et');from k280 import *;from rvonly import load as rvload;import glob,os
part=int(sys.argv[1])
def price(m,quiet=True):
    a={}
    for s in('t','v','p'):
        B=search(m,s,Ps=(1800,2800,3800,5500));n=len({'t':m.j.tt,'v':m.j.t,'p':m.pt}[s]);c=B[0][0];k=max(1,c/max(1,n-7));a[s]=(c,k)
    m.j.we=m.j.we/np.sqrt(a['t'][1]);m.j.w=m.j.w/np.sqrt(a['v'][1]);m.ps=m.ps/np.sqrt(a['p'][1])
    B=search(m,'tvp',Ps=(1800,2800,3800,5500));c,x=B[0][0],np.array(B[0][1:6]);d=m.derived(x);r=m.parts(x);return c-sum(a[s][0]/a[s][1] for s in a),d,[round(float((q**2).sum()),1) for q in r[:3]]
J=[('right',None,None)]+[('velocities of',o,None) for o in('102929927','350132371','417497545','468887783','332488398','76989773','138650903','27845677','291145873','233193944','418292424')]
from posx import SID
J+=[('positions of',None,s) for s in SID if s!=T][:8]+[('positions of',None,'102929927')]
SID=dict(SID);SID['102929927']='1121970222222273280'
for i,(lab,v,p) in enumerate(J):
    if i%2!=part: continue
    m=M(T,SID[p] if p else S,jt=20.,js=.8,jp=.075)
    if v: m.j.t,m.j.y,s=rvload(v);m.j.w=1/np.hypot(s,.8)
    try:
        D,d,c=price(m);ok=.3<d['m3']<6 and .3<d['mpair']<6 and d['light_pair']>-.05;print(lab,v or p or '','D %.1f P %.0f e %.2f m3 %.2f pair %.2f light pair %.2f'%(D,d['P'],d['e'],d['m3'],d['mpair'],d['light_pair']),'believable' if ok else 'not believable',c,flush=True)
    except Exception as x: print(lab,v,p,repr(x)[:80],flush=True)
print('end')
