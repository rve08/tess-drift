# warp the clock of real light curves by a known signal; does the pipeline return it?
import sys,csv,numpy as np;sys.path.insert(0,'claude')
import pipeline as p,analyze as a
rng=np.random.default_rng(7);rows=list(csv.DictReader(open('data/pilot.csv')))[:30];hit={20:[0,0],60:[0,0],200:[0,0]};rat=[];null=0;nn=0
for r in rows:
    z=p.fetch(int(r['tic']))
    if not z:continue
    try:b=p.solve(z,float(r['period_d']),float(r['t0_btjd']));j=a.judge(a.table(b))
    except Exception:continue
    if not j or j['flag']:continue
    for A in hit:
        Pm=rng.uniform(400,1500);ph=rng.uniform(0,6.28);g=lambda t:A*np.sin(2*np.pi*t/Pm+ph)/86400
        z2=dict(z);z2['t']=z['t']+g(z['t'])
        try:b=p.solve(z2,float(r['period_d']),float(r['t0_btjd']));T=a.table(b);j=a.judge(T)
        except Exception:continue
        if not j:continue
        hit[A][1]+=1;hit[A][0]+=j['flag']
        t=np.array([x[2] for x in T if x[0]=='p']);y=np.array([x[4] for x in T if x[0]=='p']);M=np.c_[np.ones(len(t)),t-t.mean()]
        m=g(t)*86400;m=m-M@np.linalg.lstsq(M,m,rcond=None)[0];y=y-M@np.linalg.lstsq(M,y,rcond=None)[0]
        if A==200:rat.append((m@y)/(m@m))
print('injected amplitude: flagged/total',hit,'| recovered/true amplitude at 200 s: median',np.round(np.median(rat),3),'range',np.round([min(rat),max(rat)],3))
