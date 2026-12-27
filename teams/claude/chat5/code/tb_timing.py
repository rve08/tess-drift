# Test (a): fit the eclipse times only, from random starts, and let gravity predict the tilt. The measured tilt is not used anywhere in the fit.
import sys,json,time,pickle,glob;sys.path.insert(0,'code')
from tb_mc import *
if __name__=='__main__':
    t=int(sys.argv[1]);n=int(sys.argv[2]);sd=int(sys.argv[3]);prior={k:tuple(v) for k,v in json.loads(sys.argv[4]).items()};S=setup(t,prior,'timing');S.jit=4.;sp=(S.ck['s'][0]-S.ck['p'][0])%S.P;k0=pickle.load(open(sorted(glob.glob(f'out/tb2_{t}_*.pkl'))[0],'rb'))[0][0][2][1];B=[];t0=time.time();e=S.tt<S.tt.min()+380;l=S.tt>S.tt.max()-380;w=1/S.te**2;meas=np.average(S.tv[l],weights=w[l])-np.average(S.tv[e],weights=w[e]);print('measured tilt change %.4f deg'%meas,flush=True)
    for i,p in enumerate(starts(S,n,sd)):
        r=S.fit2(p,[0,k0,0],36);z=S.res2(r.x,True)
        if not isinstance(z,tuple):continue
        _,inn,(ty,tt,inc),O=z;im=np.interp(S.tt,tt,inc);d=im[l].mean()-im[e].mean();B.append((2*r.cost,r.x,inn,d));print(i,'chi2 %.1f'%(2*r.cost),'predicted tilt change %+.4f'%d,'m3 %.2f Po %.0f eo %.2f io %.0f mutual %.1f'%(r.x[2],np.exp(r.x[5]),np.hypot(r.x[6],r.x[7]),r.x[9],imut(S.i0+r.x[4],r.x[9],r.x[10])),round(time.time()-t0),'s',flush=True)
    B.sort(key=lambda b:b[0]);pickle.dump((B,meas),open(f'out/timing_{t}_{sd}.pkl','wb'));print('BEST',[(round(b[0],1),round(b[3],4)) for b in B[:10]])
