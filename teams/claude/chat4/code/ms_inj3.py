# planted third stars in the systems where none was seen, and the shuffle test for the two systems whose bright star IS the third star
import sys; import ctl3; from ctl3 import *; from pervisit import pv
PRED={'164557531':21.,'141685465':16.,'164784457':46.}
def init2(tic,lt): 
    ctl3.init(tic,'timing'); S=ctl3.S; T=ctl3.T; tot=1.0
    if lt: S.d.F=S.d.F+lt*TT[T[2]][1]*np.exp(-2j*np.pi*(ctl3.g-PRED[tic]*S.out)[:,None]*S.d.f/V); ctl3.E.set(); h=opt(lambda p:ctl3.E.chi(stars(S,p,(T[0],T[1]),2)),[ctl3.base[0][1]*0+BEST[tic][1][0],BEST[tic][1][1],BEST[tic][1][2],BEST[tic][1][6],BEST[tic][1][7]],[2,2,2,5,5],900); ctl3.base=stars(S,h[1],T[:2],2); ctl3.b0=h[0]
if __name__=='__main__':
    for tic in PRED:
        for lt in (.02,.05,.10):
            init2(tic,lt); r=ctl3.gain(ctl3.S.out)
            with Pool(2,initializer=init2,initargs=(tic,lt)) as p: z=np.array(p.map(ctl3.f,range(200),chunksize=10))
            print('planted',tic,'%.0f%% light at %.0f km/s: gain %.1f at K %d light %.3f | shuffles max %.1f, as good %d ->'%(100*lt,PRED[tic],r[0],r[1],r[3],z.max(),(z>=r[0]).sum()),'FOUND' if (z>=r[0]).sum()==0 and PRED[tic]/3<r[1]<1.3*PRED[tic] else 'missed',flush=True)
    for tic,T,vs,v0 in (('142148228',6587,127,10),('264508409',4868,3.3,-18)):
        for orb in ('timing','gaia'):
            S=Gen(tic,orbit=orb); E=Fit(S); S.white(v0-(14 if tic[0]=='1' else 8)*S.out); E.set(); q=opt(lambda p:E.chi([(T,p[1],p[2]-p[0]*S.out)]),[8,vs,v0],[4,5,4]); c0=opt(lambda p:E.chi([(T,p[0],np.full(len(S.out),p[1]))]),[vs,v0],[5,4])[0]; p=pv(S,E,T,q[1][1],q[1][2]); W=1/(p[:,1]**2+1); rng=np.random.default_rng(3)
            def g(o): D=np.c_[np.ones(len(o)),o]; c,*_=np.linalg.lstsq(D*W[:,None]**.5,p[:,0]*W**.5,rcond=None); r=p[:,0]-D@c; m=np.average(p[:,0],weights=W); return (W*(p[:,0]-m)**2).sum()-(W*r**2).sum(),-c[1]
            r=g(S.out); z=np.array([g(S.out[rng.permutation(len(S.out))])[0] for _ in range(2000)]); i=np.arange(len(S.out)); hv=[]
            for mk in (i%2==0,i%2==1): E.set(mk); hv.append(opt(lambda p:E.chi([(T,q[1][1],p[1]-p[0]*S.out)]),q[1][[0,2]],[4,4])[1]); 
            print('bright star',tic,orb,'K_AB %.2f'%S.Kab,'spectra gain %.0f, K %.2f vsini %.1f v %.2f'%(c0-q[0],*q[1]),'| velocities: gain %.0f K %.2f; 2000 shuffles max %.0f as good %d'%(r[0],r[1],z.max(),(z>=r[0]).sum()),'| halves K',np.round([h[0] for h in hv],2),flush=True)
