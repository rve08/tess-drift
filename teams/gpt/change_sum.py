from change_fit import *
def results():
    k=known();rows=[];ds=[];bs=[]
    for s,r in ids.items():
        fn=dest/(s+'.npz')
        if not fn.exists():continue
        with np.load(fn) as a:
            d=a['test'];b=a['box'];h=a['scores']
            dn=d/max(1,np.percentile(d[0,1:],99))
            bn=b/max(1e-6,np.percentile(b[1:],99))
            ds.append(dn);bs.append(bn)
            rows.append(dict(tic=r['tic'],gaia=s,n=len(a['t']),P_in=r['P_in'],P_out=float(a['P']),known=k[s],nA=a['counts'][0],nB=a['counts'][1],eligible=int(a['eligible']),halves=int(a['halves']),minSN=np.min(a['sn']),depth1=a['d'][0,0],depth2=a['d'][1,0],drift=float(a['lin'][0]),swing=np.linalg.norm(a['swing']),test='linear' if h[0]>=h[1] else 'swing',drift_score=dn[0,0],drift_p=(1+sum(d[0,1:]>=d[0,0]))/d.shape[1],second_period=a['mode'][0],second_score=bn[0],second_p=(1+sum(b[1:]>=b[0]))/len(b),rank=max(dn[0,0],bn[0])))
    D=np.array(ds);B=np.array(bs)
    # Use the same empirical scaling for all trials. Estimate false counts for the two searches separately and sum.
    nd=D[:,0,1:];nb=B[:,1:]
    def expected(x):return ((nd>=x).sum()+(nb>=x).sum())/nb.shape[1]
    threshold=np.nextafter(np.sort(np.r_[nd.ravel(),nb.ravel()])[-nb.shape[1]-1],np.inf)
    ok=np.array([r['eligible'] and r['halves'] for r in rows],bool)
    for r in rows:r.update(expected=expected(r['rank']))
    rows.sort(key=lambda r:r['rank'],reverse=True)
    with open('change_all.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print('tested, eligible, halves, known',len(rows),sum(r['eligible'] for r in rows),sum(ok),sum(bool(r['known']) for r in rows))
    print('threshold',threshold,'expected',expected(threshold),'false by type',[(a>=threshold).sum()/a.shape[1] for a in [nd,nb]])
    print('all, eligible linear injections')
    print((D[:,:,1:]>=threshold).mean(axis=(0,2)),(D[ok,:,1:]>=threshold).mean(axis=(0,2)))
    print('pass',sum(D[:,0,0]>=threshold),sum(B[:,0]>=threshold))
    for r in rows[:8]+sorted(rows,key=lambda a:-a['drift_score'])[:3]:
        print(r['tic'],r['test'],np.round([r[k] for k in ['n','nA','nB','depth1','depth2','drift','swing','drift_score','second_period','second_score','expected']],4))
    return rows
if __name__=='__main__':results()
