import sys;sys.path.insert(0,'code')
from tb_final import *
t=int(sys.argv[1]);f=sys.argv[2];ns=int(sys.argv[3]);span=float(sys.argv[4]);long_=float(sys.argv[5]) if len(sys.argv)>5 else 0
d,P,L,I,ne=get(f,n=ns,seed=4);S=setup(t,PR[t],'both',TBP);R=[];t0=time.time()
for p,inn in zip(P,I):
    S.inner=list(inn);q=S.el(S.expand(p));w=window(q,t,span,n=600);R.append((w[0],w[1],S.i0+p[4]))
R=np.array(R);print(t,'eclipses stop in year',np.nanpercentile(R[:,0],[2.5,16,50,84,97.5]).round(),'(never within span: %d of %d)'%(np.isnan(R[:,0]).sum(),len(R)),'| started',np.nanpercentile(R[:,1],[2.5,16,50,84,97.5]).round(),'(earlier than span: %d)'%np.isnan(R[:,1]).sum(),'tilt now',np.percentile(R[:,2],[16,50,84]).round(2),round(time.time()-t0),'s',flush=True)
if long_:
    for p,inn in list(zip(P,I))[:4]:
        S.inner=list(inn);q=S.el(S.expand(p));o=evo(q,2600.,365.25*long_,1/32.,1500);a,c=ecl(o,t);print('   %d years: stretch %.3f to %.3f (now %.3f), tilt to the sky %.0f to %.0f, angle between orbits %.1f to %.1f, eclipses %.0f%% of the time, closest %.1f solar radii'%(long_,o[:,1].min(),o[:,1].max(),o[0,1],o[:,2].min(),o[:,2].max(),o[:,4].min(),o[:,4].max(),100*(a|c).mean(),(o[:,6]*(1-o[:,1])).min()*215.03),round(time.time()-t0),'s',flush=True)
