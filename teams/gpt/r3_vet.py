"""Inspect local baselines and positive controls on the identical grid."""
from r3_dips import *
def vet(tic):
    p=float(inner[tic]['period'])
    chosen=[]; rows=[]
    for s,(t,y,err) in data(tic).items():
        keep=mask(tic,s,t)
        r=residual(t,y,p)
        sap,bg,crowd=raw(tic,s,t)
        a=residual(t,sap,p)
        for dt in widths:
            result=scan(t,r,keep,dt,1000*np.median(err))
            if result is None:continue
            z,depth,sigma,left,right=result
            for sign in [1,-1]:
                score=np.where(np.isfinite(z),np.minimum(sign*left,sign*right)/sigma,-np.inf)
                # test independent peaks in both directions
                for _ in range(10):
                    i=score.argmax()
                    if score[i]<2.5:break
                    tc=t[i]
                    v=med(t,r,keep,tc,dt)
                    w=med(t,a,keep,tc,dt)
                    h=med(t,bg,keep,tc,dt)
                    strength=min(score[i],min(sign*(v[[0,2]]-v[1]))/sigma)
                    if strength>2.5:
                        rows.append(dict(tic=tic,sector=s,btjd=tc,width=dt,sign=sign,score=strength,depth=contrast(v),SAP=contrast(w),bg_change=contrast(h),central=v[1],left=v[0],right=v[2],crowd=crowd))
                    score[abs(t-tc)<dt/1440]=-np.inf
    for d in sorted(rows,key=lambda a:-a['score']):
        if any(abs(q['btjd']-d['btjd'])<max(d['width'],q['width'])/1440 and q['sign']==d['sign'] for q in chosen):continue
        chosen.append(d)
    for sign in [1,-1]:
        subset=[r for r in chosen if r['sign']==sign and not (tic=='256368884' and r['sector']==82)]
        print(tic,sign,sum(r['score']>=5 for r in subset),flush=True)
        for d in subset[:2]:print(' '.join(str(round(float(x),3)) for x in d.values()),flush=True)
    return chosen
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        save('r3_vet.csv',[r for rows in pool.map(vet,TICS) for r in rows])
