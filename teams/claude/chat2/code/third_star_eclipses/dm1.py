import dmsge as d,numpy as np,pickle,time,sys
from concurrent.futures import ProcessPoolExecutor
def job(a):
    sg,mA,mB,mC,RA,RB,RC,lB,lC,i2,dO,Tc,es=a;d.SGN=sg;x=dict(d.X0,mA=mA,mB=mB,mC=mC,RA=RA,RB=RB,RC=RC,lB=lB,lC=lC,i2=i2,dO=dO,Tc=Tc,es=es)
    try: f=d.fit(x,max_nfev=60);return sg,f.cost,f.x
    except Exception as e: return sg,1e9,repr(e)
if __name__=='__main__':
    print(len(d.RV),d.RV.round(1).tolist(),len(d.W),sum(len(w[1]) for w in d.W));rng=np.random.default_rng(1);A=[]
    for sg in(1,-1):
        for _ in range(7): A.append((sg,rng.uniform(1.8,2.6),rng.uniform(1.6,2.2),rng.uniform(.7,1.8),rng.uniform(1.6,2.3),rng.uniform(1.4,2.),rng.uniform(.7,1.6),rng.uniform(.4,.9),rng.uniform(.03,.25),rng.uniform(89.3,90.7),rng.uniform(-4,4),rng.uniform(2790.2,2791.),rng.uniform(-.1,.1)))
    t=time.time();R=[]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(job,A): R.append(r);print(r[0],round(r[1],1),[f'{n}={v:.4g}' for n,v in zip(d.NM,r[2])] if r[1]<1e8 else r[2],round(time.time()-t),flush=True);pickle.dump(R,open('dm1.pkl','wb'))
