import sys,pickle;sys.path.insert(0,'code')
from v516c import *
out=pickle.load(open('out/v516_shape.pkl','rb'));prev=out[.25][1];S0=[[r1,k,J,.4,.5,f,ci,0,0,0] for r1 in(.1,.12,.14) for k in(.6,.85,1.1) for J,f in((.5,.02),(.8,.02),(.6,.3)) for ci in(.13,.17)]
rng=np.random.default_rng(3)
for h in(.27,.3,.33,.36,.4,.45,.5):
    b=fit(h,[prev]+[S0[i] for i in rng.choice(len(S0),6,replace=False)]);prev=b.x;q=b.x;m=model(q,h);out[h]=(2*b.cost,b.x);print('e sin w %+.2f: chi2 %.0f (main %.0f, second %.0f of 144) | r1 %.3f r2 %.3f J %.3f f3 %.2f tilt %.2f e %.3f w %.1f u %.2f %.2f'%(h,2*b.cost,(((DD['p'][1]-m['p'])/np.hypot(DD['p'][2],FL['p']))**2).sum(),(((DD['s'][1]-m['s'])/np.hypot(DD['s'][2],FL['s']))**2).sum(),q[0],q[0]*q[1],q[2],q[5],np.degrees(np.arccos(q[6])),np.hypot(h,ecos(h,.6225)),np.degrees(np.arctan2(h,ecos(h,.6225))),q[3],q[4]),flush=True);pickle.dump(out,open('out/v516_shape.pkl','wb'))
