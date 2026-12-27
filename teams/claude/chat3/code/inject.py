from asassn import *
import sys
harm=int(sys.argv[1]) if len(sys.argv)>1 else 2;block=float(sys.argv[2]) if len(sys.argv)>2 else 180.
d=load(block=block);F=Fit(d,harm=harm);C=np.hstack([F.B,(F.w*~F.gap)[:,None],(F.w*F.gap)[:,None]]);F.setnoise(C);x=F.solve(C)
print('harm',harm,'block',block,'columns',F.base.shape[1],'real data: k_out %.2f k_gap %.2f c_V %.0f c_g %.0f'%(x[2],x[3],x[0],x[1]))
res=F.res.copy();dep=F.depth.copy();m0=F.m.copy()
def fake(kout,kgap,rng):
    f1,_,f2,_=ecl(F.ph0-(C@np.array([0,0,kout,kgap]))/86400/PIN)
    clean=m0-res                                     # fitted model; replace only its eclipse part
    g1,_,g2,_=ecl(F.ph0-(C@x)/86400/PIN)
    base=clean-(F.B@dep[:,0])*g1-(F.B@dep[:,1])*g2
    # shuffle whole visits of residuals inside the same camera, so nightly correlated noise stays intact
    r=np.empty(len(res))
    for c in set(F.cam):
        i=np.where(F.cam==c)[0];n=len(i);s=rng.integers(200,n-200);r[i]=np.roll(res[i],s)
    return base+(F.B@dep[:,0])*f1+(F.B@dep[:,1])*f2+r
rng=np.random.default_rng(5);n=int(sys.argv[3]) if len(sys.argv)>3 else 60
for truth in [(1,1),(0,0)]:
    o=[]
    for _ in range(n):
        F.m=fake(*truth,rng);o.append(F.solve(C)[2:])
    o=np.array(o);print('planted',truth,'recovered mean',np.round(o.mean(0),3),'spread',np.round(o.std(0),3))
F.m=m0
