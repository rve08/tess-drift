
import sys,time;sys.path.insert(0,'/home/claude/rv/bv');from td import *
import td;sd=int(sys.argv[1]);td.FLIP=sd%2==1;rng=np.random.default_rng(sd);t0=time.time();best=[]
while time.time()-t0<float(sys.argv[2]):
    try: r=solve(start(rng),(12,12,14,30))
    except Exception as x: print(repr(x)[:80]);continue
    d,rv_,z,o=res(r.x,full=True);best.append((2*r.cost,*r.x));best.sort(key=lambda z:z[0]);np.save(D+f'te_{sd}.npy',np.array(best))
    if best[0][0]==2*r.cost: print(round(time.time()-t0),'chi2 %.0f times %.0f/%d speeds %.0f/%d scales inner %.2f outer %.2f'%(2*r.cost,(d**2).sum(),n,(rv_**2).sum(),len(v),z[1],z[2]),dict(zip(N,r.x.round(3).tolist())),flush=True)
print(len(best),'starts; best',[round(z[0]) for z in best[:10]])
