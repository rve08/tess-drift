# For each good solution, start from its geometric twins: same light-travel wave, but the outer orbit runs the other way round, or its node is mirrored. Which twins survive?
import sys,json,time;sys.path.insert(0,'code')
from tb_mc import *
t=int(sys.argv[1]);prior={k:tuple(v) for k,v in json.loads(sys.argv[2]).items()};nbest=int(sys.argv[3]);S=setup(t,prior,'both');S.jit=3.;L=[]
for f in glob.glob(f'out/tb2_{t}_*.pkl'):L+=pickle.load(open(f,'rb'))[0]
L.sort(key=lambda b:b[0]);B=[];t0=time.time();done=[]
for c,x,inn in L[:nbest]:
    for lab,f in (('same',lambda p:p),('reversed',lambda p:np.r_[p[:9],180-p[9],p[10]+180]),('node mirrored',lambda p:np.r_[p[:10],-p[10]]),('both',lambda p:np.r_[p[:9],180-p[9],180-p[10]]),('tilt to sky mirrored',lambda p:np.r_[p[:9],180-p[9],p[10]]),('node+180',lambda p:np.r_[p[:10],p[10]+180])):
        p=f(x.copy());p[10]=(p[10]+180)%360-180;r=S.fit2(p,inn,24);B.append((2*r.cost,r.x,list(S.inner)));q=r.x;print('%-21s chi2 %.1f -> %.1f  m3 %.2f Po %.0f eo %.2f io %.1f dOm %.1f mutual %.1f'%(lab,c,2*r.cost,q[2],np.exp(q[5]),np.hypot(q[6],q[7]),q[9],(q[10]+180)%360-180,imut(S.i0+q[4],q[9],q[10])),round(time.time()-t0),'s',flush=True)
B.sort(key=lambda b:b[0]);pickle.dump((B,S.sgn),open(f'out/tb2_{t}_99.pkl','wb'));print('DONE')
