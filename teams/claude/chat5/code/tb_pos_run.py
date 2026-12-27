# The test of RULE_tilted_orbits.md on the real position files
import sys;sys.path.insert(0,'code')
from tb_pos import *
import tb_post
CH={260502102:['out/mc_260502102_both_1.pkl'],141685465:['out/mc_141685465_both_pro_1.pkl','out/mc_141685465_both_retro_2.pkl'],373915220:['out/mc_373915220_both_pro_1.pkl']}
tg,tp=int(sys.argv[1]),int(sys.argv[2]);S=setup(tg,PR[tg],'both',TBP);S.jit=4.;V=ap.load(SID[tp]);pos=ap.Pos(V);t0=time.time()
print('gravity of',tg,'positions of',tp,'| visits',len(V),'kept',pos.n,'from %.0f to %.0f'%(pos.t.min(),pos.t.max()),'floor %.3f mas'%pos.floor,'multipeak %d blended %d'%(V[:,6].sum(),V[:,7].sum()),'| chi2 straight line %.0f, degree 2 %.0f, degree 3 %.0f, smooth (deg 5) %.0f'%(pos.chi_line,pos.poly(2),pos.poly(3),pos.chi_poly),flush=True)
R=dict(grav=tg,pos=tp);best=None;seeds=[]
for f in CH[tg]:
    d,P,L,I,B,N=tb_post.load(f,n=400,seed=11);g=grav_only(S,P,I,L,3);seeds+=[(np.log(outer(p)[0]),outer(p)[1],outer(p)[2]/outer(p)[0]) for p in P[:40]]
    J=joint(S,pos,P,I,nstart=4 if tg==tp else 3,verbose=False);print(' ',f.split('mc_')[1],'gravity alone %.1f'%g[0],'| shared fits:',[(round(b[0],1),'mirror' if b[1]<0 else 'direct',round(float(imut(S.i0+b[2][4],b[2][9],b[2][10])),1),round(float(np.exp(b[2][5])))) for b in J[:4]],round(time.time()-t0),'s',flush=True)
    if best is None or J[0][0]-g[0]<best[0][0]-best[1][0]:best=(J[0],g,f,J)
ca,x=alone(pos,seeds);b,g,f,J=best;D=b[0]-ca-g[0];q=outer(b[2]);S.mir=b[1];i=q[4] if b[1]>0 else np.pi-q[4];c,a,O=pos.tied(q[0],q[1],q[2],q[3],i);lin,le=pos.plx(q[0],q[1],q[2],q[3],i);apair=tb_post.derive(b[2][None],np.array([b[3]]),S.i0)
print('  positions alone %.1f (P %.0f e %.2f Tp %.0f)'%(ca,*x),'| D = %.1f'%D,'| shared orbit P %.0f e %.3f w %.1f i %.1f Tp %.1f m3 %.3f mutual %.1f'%(q[0],q[1],np.degrees(q[3])%360,np.degrees(i),q[2],b[2][2],imut(S.i0+b[2][4],b[2][9],b[2][10])),'light centre %.3f mas, parallax %.3f+-%.3f, pair orbit %.3f AU, ratio %.3f'%(a[0],lin[2],le[2],apair['pair_orbit_au'][0],a[0]/lin[2]/apair['pair_orbit_au'][0]),flush=True)
pickle.dump(dict(best=best,D=D,alone=(ca,x),floor=pos.floor),open(f'out/pos_{tg}_{tp}.pkl','wb'))
