from slide_test import *
def vet(s):
    a,b,ls=data(s)
    a=clean(a)
    r=json.loads((R/(s+'.json')).read_text())
    q=np.array(ls[r['which']]['q'])
    base=prepare(a,q)
    dn=light(a[5])[None,:]
    extra=evaluate(s,1999,extra=True)[0]
    rng=np.random.default_rng(907)
    def score(p):
        return statistic(*prepare(a,p),dn)[0]
    values=np.array([score([q[0],q[1],q[2]+m,q[3]]) for m in np.linspace(0,tau,181)[:-1]])
    alt=np.array([score([np.exp(rng.uniform(np.log(20),np.log(12000))),rng.uniform(.01,.8),rng.uniform(0,tau),0]) for _ in range(500)])
    # constant blend + changing blend due to proper motion, separate from a moving third body
    x=(a[0]-2600)/1000
    y,X,B,w=base
    slope=statistic(y,np.c_[X,B[:,:2]*(x*dn[0])[:,None]],B,w,dn,True)
    cleanmask=a[7]==0
    clean_score=evaluate(s,0,omit=cleanmask)[0]['score'] if cleanmask.sum()>=20 else None
    # Fit expected projected Keplerian ellipse with orthogonal sky axes; constrain inclination
    # by scanning ratio of minor to major axis
    Y=np.c_[X,B[:,:2]*dn.T]
    Z=B[:,2:]*dn.T
    Q=np.linalg.qr(Y)[0];res=y-Q@(Q.T@y);z=Z-Q@(Q.T@Z)
    best=(np.inf,)
    for ci in np.linspace(-1,1,101):
        A=np.c_[z[:,0]+ci*z[:,3],z[:,1]-ci*z[:,2]]
        c=np.linalg.lstsq(A,res,rcond=None)[0];e=res-A@c
        if e@e<best[0]:best=e@e,ci,np.linalg.norm(c)
    chi,ci,amp=best
    signal=(res@res-chi)/max(1,chi/(len(y)-Y.shape[1]-3))
    # test whether sky shifts are concentrated in one season
    yr=np.floor((a[0]-1600)/365).astype(int)
    season=[]
    for j in np.unique(yr):
        if (yr!=j).sum()<20:continue
        az=a[:,yr!=j];h=prepare(az,q)
        season.append(float(statistic(*h,light(az[5])[None,:])[0]))
    K=r['K'];p=q[0];ax=K*p*86400*np.sqrt(1-q[1]**2)/tau/149597870.7
    return dict(tic=ids[s]['tic'],score=r['score'],extra=extra['score'],extra_p=extra['p'],no_flags=clean_score,linearblend=slope['score'],ellipse=signal,amp=amp,cosi=ci,plx=r['plx'],aRVsini= ax,au=amp/r['plx'],phasebest=int(np.argmax(values)*2),phasefrac=np.mean(values>=values[0]),better=int(sum(alt>=values[0])),seasonmin=min(season) if season else 0)
def neighbours(s):
    p=R/('nb_'+s+'.csv')
    if ids[s]['tic'] in C:p=Path('../gemini/cache/hidden')/('neighbours_'+s+'.csv')
    if not p.exists():
        import r3_tap
        r3_tap.folder=R
        ra,de=[float(ids[s][k]) for k in ['ra','dec']]
        r3_tap.tap(f'SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,pmra,pmdec,ruwe,DISTANCE(POINT({ra},{de}),POINT(ra,dec))*3600 AS sep_arcsec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{de},0.009)) ORDER BY sep_arcsec','nb_'+s,True)
    rows=list(csv.DictReader(open(p)))
    main=next(q for q in rows if q['source_id']==s)
    print('field',ids[s]['tic'],'plx',main['parallax'],'ruwe',main['ruwe'],'G',main['phot_g_mean_mag'],'others',[(round(float(q['sep_arcsec']),2),round(float(q['phot_g_mean_mag'])-float(main['phot_g_mean_mag']),2)) for q in rows if q['source_id']!=s and q['phot_g_mean_mag'] and float(q['phot_g_mean_mag'])<float(main['phot_g_mean_mag'])+8][:8])
if __name__=='__main__':
    for tic in sys.argv[1:] or C:
        s=next(k for k in ids if ids[k]['tic']==tic)
        q=vet(s)
        print({k:round(float(v),3) if v is not None else None for k,v in q.items()})
        (R/('vet_'+s+'.json')).write_text(json.dumps(q))
        if 'field' in __import__('os').environ or tic in C:neighbours(s)
