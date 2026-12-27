from laps68_lc import *
def read(path):return list(csv.DictReader(open(path)))
spur={r['source_id']:r for r in read(D/'spur.csv')}
eligible={r['source_id'] for r in read(D/'advice.csv')}
met=read('laps68_metrics.csv')
res=read('laps68_residuals.csv')
assert len(spur)==len(met)==len(res)==len(stars)==60
def coverage(t,p,w=.25):
    # Union of possible event centers, then integrate the number of distinct cycles hit per phase.
    s=np.flatnonzero(np.diff(t)>w)
    left=t[np.r_[0,s+1]]-w/2;right=t[np.r_[s,len(t)-1]]+w/2
    x=np.r_[0,left%p,right%p,p]
    h=np.r_[sum(np.floor(right/p)-np.floor(left/p)),np.ones(len(left)),-np.ones(len(left)),0]
    j=x.argsort(kind='stable')
    m=h[j].cumsum()[:-1];v=np.diff(x[j])/p
    return [v[m>=n].sum() for n in (1,2,3)]
def ci(k,n):
    x=k/n;z=1.959964;b=1+z*z/n;c=(x+z*z/2/n)/b
    d=z*np.sqrt(x*(1-x)/n+z*z/4/n**2)/b
    v=np.array([x,c-d,c+d])
    return np.round(v*100,2),np.rint(v*13842).astype(int)
notes={
0:'Deep minima at 3291.196, 3297.848 and 3311.152 BTJD. BLS near 6.65 d.',
5:'One deep dip at BTJD 1804.597. Neither clock independently repeated. A much weaker nearby dip does not establish a period.',
7:'Repeated deep dips at 7.97 d. High predictive score at NSS only.',
8:'3.815 d eclipses plus separate 0.126637 d modulation. NSS/EB near 2/5. No independent 9.537 d pattern.',
12:'Alternating intervals near 1.63 and 2.08 d. Repeats at 3.71464 d across eight sectors.',
19:'Weak but repeated minima. BLS recovers the EB period.',
28:'Deep repeating 8.65 d pattern. NSS/EB near 4/3. No independent 6.49 d pattern.',
31:'Ellipsoidal model. Persistent smooth double wave, LS at half EB. No secure discrete eclipses.',
32:'Raw aperture confirms the EB period much more clearly than the corrected flux.',
33:'Ellipsoidal model. Double wave at EB with unequal minima. No secure discrete eclipses.',
36:'Diluted. Both minima in the median fold. Positive primary loss in all eight sectors.',
41:'Deep repeat at 15.94 d, coherent at NSS, BLS near 15.93 d.',
43:'Paired minima in the median fold. BLS recovers the EB period.',
45:'Noisy cutouts. Primary loss in all seven sectors, BLS recovers EB.',
46:'Sector 101 highly unstable. Excluded for verdict and window. EB score recovers in remaining six sectors.',
48:'Two minima 9.20 d apart in sector, raw fold confirms EB across sectors.',
53:'Raw double wave with unequal minima. Corrected flux suppresses signal. Eclipse morphology uncertain.',
59:'Repeated dips near 13.78 d supported by BLS and raw fold.'}
rows=[]
for i,(r,a,b) in enumerate(zip(stars,met,res)):
    s=r['source_id'];u=spur[s]
    assert s==a['source_id'] and a['i']==b['i']==str(i)
    p=float(a['eb']);n=float(a['nss']);t,y,raw,k,_=load(i)
    if i==46:
        use=k!=101;t,y,raw,k=[v[use] for v in [t,y,raw,k]]
    f=num(u,'phot_g_scanangle_sig24',np.nan);g=num(u,'astro_scanangle_sig35',np.nan)
    ip=num(u,'phot_g_corr_ipd',np.nan)
    warning=(f>7.984 or (5.469<f<=7.984 and g>3.715))
    v='NSS only' if i in (0,7,8,28,41,59) else 'neither' if i==12 else 'uncertain' if i==5 else 'EB only'
    first=coverage(t[k==min(k)],n);all_=coverage(t,n)
    if i!=46:assert abs(all_[0]-float(a['pAll']))<1e-8
    width=num(r,'derived_primary_ecl_duration',np.nan)
    exp=width*num(r,'g_num_obs')
    item=dict(source_id=s,tic=a['tic'],verdict=v,reason=notes.get(i,'Repeatable EB fold. No second clock established.'),P_EB=p,P_NSS=n,NSS_longer=int(n>p),solution=r['solution_type'],other_days={12:3.71464,8:.126637}.get(i,''),model=r['model_type'],sectors=len(np.unique(k)),points=len(t),product='standard' if info[s]['items'] else 'TESSCut',cvEB=b['ebcv'],cvRawEB=b['rawcv'],cvDouble=fold(t,y,2*p),cvHalf=fold(t,y,.5*p),cvNSS=fold(t,y,n),cvRawNSS=fold(t,raw,n),cvResidualNSS=b['nss_after'],cvOther=fold(t,y,{8:.126637,12:3.71464}[i]) if i in (8,12) else '',LS_median_d=a['pLS'],BLS_median_d=a['pBLS'],p1first=first[0],p2first=first[1],p3first=first[2],p1all=all_[0],p2all=all_[1],p3all=all_[2],p1wide=coverage(t,n,2)[0],p1EB=coverage(t,p)[0],p2EB=coverage(t,p)[1],eligible=int(s in eligible),phot_sig24=f,astro_sig35=g,ipd=ip,tab1511=int(warning) if s in eligible else '',extended=int(warning),scan=int(abs(ip)>.5 or f>5),ranklow=int(num(r,'global_ranking')<.5),few=int(num(r,'g_num_obs')<50),expected=exp if np.isfinite(exp) else '',sparse=int(exp<3) if np.isfinite(exp) else '',skewhigh=int(num(r,'g_skewness')>4.5))
    for name in ['g_median','global_ranking','g_num_obs','g_skewness','derived_primary_ecl_duration','derived_primary_ecl_depth','frequency_rv_consistency_flag']:item[name]=r[name]
    if not np.isfinite(f):
        item.update(extended='',tab1511='',scan=1 if abs(ip)>.5 else '')
    for field in ('phot_sig24','astro_sig35','ipd'):
        if not np.isfinite(item[field]):item[field]=''
    if i==46:
        # Discovery summaries include the unstable sector, so omit them from the final table.
        item.update(LS_median_d='',BLS_median_d='')
    if v in ('NSS only','neither'):
        alt=n if v=='NSS only' else 3.71464
        # Remove a local median template indexed by the alternative period.
        def subtract(t,y,p):
            ix=np.argsort(t%p)
            cnt=max(3,int(len(t)/200)//2*2+1)
            res=y.copy()
            res[ix]-=median_filter(y[ix],cnt,mode='wrap')
            return res
        z=subtract(t,y,alt)
        if i==8:z=subtract(t,z,.253274)
        item['cvEBafter']=fold(t,z,p)
    rows.append(item)
save('kill_wrong_laps.csv',rows)
v=['NSS only','neither','uncertain','EB only']
for key in ['eligible','tab1511','extended','scan','ranklow','few','sparse','skewhigh','NSS_longer']:
    print(key,[(sum(r[key]==1 for r in rows if r['verdict']==j),sum(r[key]!='' for r in rows if r['verdict']==j)) for j in v])
for group in [rows,[r for r in rows if r['P_NSS']<50],[r for r in rows if r['P_NSS']>=50],[r for r in rows if r['verdict']=='NSS only']]:
    print(len(group),np.round([np.median([r[k] for r in group]) for k in 'sectors p1first p2first p3first p1all p2all p3all p1wide'.split()],4),sum(r['p2all']==0 for r in group),sum(r['p3all']==0 for r in group))
for r in rows:
    if r['verdict']!='EB only':print(r['tic'],r['verdict'],np.round([r[k] for k in 'p1first p2first p3first p1all p2all p3all p1EB p2EB expected'.split()],3),r['frequency_rv_consistency_flag'],r['eligible'],r['sparse'],r['skewhigh'])
print('sectors',sum(r['sectors'] for r in rows),'overlap',set(r['source_id'] for r in rows)&set(r['source_id'] for r in read(root/'verdicts_all.csv')))
for v in [(6,60),(6,59),(2,60),(1,60),(7,60),(8,60),(1,53),(0,115),(5,200)]:print(v,*ci(*v))
