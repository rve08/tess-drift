"""is the close pair really in the TESS light? fold on its lap, against folds on wrong laps"""
from dip import *
def seen(u):
    fs=sorted(glob.glob(D+f"lc/{u['tic']}/s*.fits"));S=[x for x in(raw(f,u['ra'],u['dec']) for f in fs) if x]
    wins=[(w[0]-2*w[1]-1,w[0]+2*w[1]+1) for w in u['win']];B=[]
    for s,t,y,te,c in S:
        ok=~np.any([(t>a)&(t<b) for a,b in wins],0) if wins else np.ones(len(t),bool)
        if ok.sum()<.35*len(t): continue
        t,y=t[ok],y[ok];y=y/(1+slow(t,y-1,np.ones(len(t),bool),2.5 if u['Ppair']<2 else 6.))
        def ex(P):
            n=int(np.clip(min(P/te,len(t)/8),10,150));b=0;L=np.ptp(t);best=-9
            if L/P<1.7: return np.nan,0
            for p in P+np.linspace(-1,1,15)*P*P/L*.12:
                m=templ((t/p)%1,y,np.ones(len(t),bool),n)
                if m is None: continue
                a=np.sum(np.clip(abs(y/m-1),0,.5)**1);b=np.sum(np.clip(abs(y-1),0,.5)**1)
                if 1-a/b>best: best=1-a/b;dp=1-m.min()/np.median(m)
            return best,(dp if best>-9 else 0)
        r=[ex(u['Ppair']*k) for k in(1,2,.5)];w=[ex(u['Ppair']*k*q)[0] for k in(1,2) for q in(1.0731,.9291,1.171,.853,1.043,.961)];
        if not np.isfinite([a for a,_ in r]).any(): continue
        k=int(np.nanargmax([a for a,_ in r]));B.append((r[k][0],np.nanmax(w),r[k][1],(1,2,.5)[k],s))
    if not B: return None
    b=np.array(B);return dict(gain=float(np.median(b[:,0])),wrong=float(np.median(b[:,1])),depth=float(np.median(b[:,2])),mul=float(np.median(b[:,3])),n=len(b))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    grp=sys.argv[1];P={u['id']:u for u in json.load(open(D+'plan.json'))[grp]};O=json.load(open(D+f'dip_{grp}.json'));f=D+f'pair_{grp}.json';Q=json.load(open(f)) if os.path.exists(f) else {};L=[i for i in O if 'fail' not in O[i] and i not in Q]
    with ProcessPoolExecutor(2) as ex:
        F={i:ex.submit(seen,P[i]) for i in L}
        for i in L:
            try: Q[i]=F[i].result()
            except Exception as e: Q[i]=None;print(i,repr(e)[:100])
    json.dump(Q,open(f,'w'));print('END')
