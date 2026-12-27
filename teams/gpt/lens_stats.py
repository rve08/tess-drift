from lens_scan import *
def trends(t,w,e,shuffle=1000,seed=50):
    rng=np.random.default_rng(seed)
    n=len(t)
    perm=np.vstack([np.arange(n),rng.permuted(np.tile(np.arange(n),(shuffle,1)),axis=1)])
    x=(t-t.min())/np.ptp(t)
    X=x[perm][:,:,None]
    W=1/e**2
    W=W[None,:,:]
    y=w-np.average(w,axis=0,weights=W[0])
    x0=X-np.sum(X*W,axis=1,keepdims=True)/W.sum(axis=1,keepdims=True)
    ss=np.sum(x0*x0*W,axis=1)
    slope=np.sum(x0*W*y,axis=1)/ss
    err=np.sqrt(np.maximum(1,np.sum((y-x0*slope[:,None,:])**2*W,axis=1)/(n-2))/ss)
    frac=slope/np.median(w,axis=0)
    z=slope/err
    agree=(z[:,0]*z[:,2]>0)&(z[:,1]*z[:,3]>0)
    rank=np.min(abs(z),axis=1)
    passes=agree&(rank>=3)&(abs(frac).min(axis=1)>=.03)
    same=z[:,0]*z[:,1]>0
    return dict(rank=rank[0],changeA=100*frac[0,0],changeB=100*frac[0,1],changeA2=100*frac[0,2],changeB2=100*frac[0,3],consistent=int(agree[0]),passed=int(passes[0]),kind_change='same' if same[0] else 'opposite',expected_same=np.mean((passes&same)[1:]),expected_opposite=np.mean((passes&~same)[1:]),shuffle_p=(1+sum((rank[1:]>=rank[0])&agree[1:]))/(shuffle+1))
def reduce(r,sourcefile):
    a=list(csv.DictReader(open(sourcefile)))
    obs=json.loads(r['obs'])
    d={};allrows=[];seasonal=[]
    for z in a:
        if int(z['count'])<2:continue
        d.setdefault(z['sec'],{})[(int(z['ap']),int(z['dip']))]=z
    groups=[];prev=-1e9
    for sec in sorted(d,key=int):
        if len(d[sec])<4:continue
        a1,a2=next(iter(obs[sec].values()))[1:]
        if a1-prev>120:groups.append([])
        groups[-1].append((sec,a1,a2));prev=a2
    nf=sum(map(len,groups));n=len(groups)
    span=(groups[-1][-1][2]-groups[0][0][1]) if n else 0
    res=dict(good_sectors=nf,good_seasons=n,good_span=span,usable=int(n>=3 and span>=1461),rank=0.,passed=0,kind_change='unmeasured',consistent=0,expected_same=0.,expected_opposite=0.,shuffle_p=1.)
    times=[];ww=[];ee=[]
    for i,group in enumerate(groups):
        times.append(np.mean([d[s][0,0]['t'] and float(d[s][0,0]['t']) for s,_,_ in group]))
        w=[];e=[]
        for ap in [0,1]:
            for j in [0,1]:
                v=np.array([[float(d[s][ap,j][k]) for k in ('width','ew','depth')] for s,_,_ in group])
                val=np.median(v[:,0]);se=max(.005*val,max(mad(v[:,0]),np.median(v[:,1]))/np.sqrt(len(group)))
                w.append(val);e.append(se)
                seasonal.append(dict(tic=r['tic'],season=i,btjd=times[-1],sec=' '.join(s for s,_,_ in group),ap=ap,dip=j,width=val,se=se,depth=np.median(v[:,2])))
        ww.append(w);ee.append(e)
    if res['usable']:res.update(trends(np.array(times),np.array(ww),np.array(ee),seed=int(r['tic'])))
    return res,seasonal
def report(rows,verbose=True):
    out=[];seasons=[]
    for r in rows:
        tic=r['tic'];src=fitsdir/(tic+'.csv')
        if not src.exists():continue
        a,b=reduce(r,src)
        alt=L/'rescue'/(tic+'.csv');period=float(r['inner']);source_='Gaia'
        if not a['usable'] and alt.exists():
            u,v=reduce(r,alt)
            if u['usable'] or u['good_seasons']>a['good_seasons']:
                a,b=u,v;source_='TESS';period=float((alt.with_suffix('.period')).read_text())
        seasons.extend(b)
        row={k:r[k] for k in ['tic','source_id','group','gmag','dec','inner','outer','kind','rate','seasons','nsec']}
        row.update(period_used=period,clock=source_)
        row.update(a)
        out.append(row)
    out.sort(key=lambda r:(r['group']=='survey',r['passed'],r['consistent'],r['rank']),reverse=True)
    if verbose:
        for label in ['survey','control','test']:
            a=[r for r in out if r['group']==label]
            print(label,len(a),'usable',sum(r['usable'] for r in a),'passing',sum(r['passed'] for r in a),'same/opp null',np.round([sum(r[k] for r in a) for k in ['expected_same','expected_opposite']],3))
            for r in a:
                if not r['passed'] and label!='test':continue
                print(r['tic'],r['clock'],r['good_seasons'],r['kind_change'],np.round([r.get(k,0) for k in 'rank changeA changeB changeA2 changeB2 shuffle_p'.split()],3))
    if out:
        keys=list(dict.fromkeys(k for r in out for k in r))
        save('eclipse_lengths.csv',[{k:r.get(k,'') for k in keys} for r in out])
    if seasons:save('length_seasons.csv',seasons)
    return out
if __name__=='__main__':
    rows=list(csv.DictReader(open('length_final.csv'))) if Path('length_final.csv').exists() else chosen(list(csv.DictReader(open(L/'observed.csv'))))
    report(rows)
