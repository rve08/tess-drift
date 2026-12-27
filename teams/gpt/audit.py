"""Cross-check tables and the frozen thresholds by direct weighted regressions."""
from collections import Counter
import csv
import numpy as np
from inventory import base,stars
from fetch import products,filename

def read(name):
    with (base/(name+'.csv')).open(newline='') as f: return list(csv.DictReader(f))

def verify():
    catalogue={x['tic'] for x in stars}
    items=products()
    assert len(catalogue)==100 and all(filename(o).exists() for o in items)
    ts=read('times')
    flags={r['tic']:r for r in read('flags')}
    diag=read('diagnostics')
    trials=read('trials')
    failed=read('failed')
    hits=Counter((r['tic'],r['type'],r['sector']) for r in read('events'))
    assert {r['tic'] for r in diag}==catalogue and len(diag)==100
    assert {r['tic'] for r in ts+failed}==catalogue
    assert {r['tic'] for r in diag if r['flag']=='True'}==flags.keys()
    eligible={r['tic'] for r in diag if int(r['sectors'])>=7}
    for r in trials:
        assert (r['tic'] in flags)==(r['native_flag']=='True')
    for amp in ('20','60','200'):
        sub=[r for r in trials if r['amp_s']==amp]
        assert len(sub)==len(eligible) and {r['tic'] for r in sub}==eligible
        print(amp,len(sub),{k:sum(r[k]=='True' for r in sub)
              for k in ('native_flag','shifted_flag','matched','recovered')},
              'too few pairs',sum(int(r['paired'])<7 for r in sub))
    for target in diag:
        tic=target['tic']
        group=[r for r in ts if r['tic']==tic]
        for r in group:
            assert 0<int(r['n_eclipses'])<=hits[tic,r['type'],r['sector']]
            pred=float(target[r['type']])+float(r['cycle'])*float(target['period'])
            assert abs((float(r['time_btjd'])-pred)*86400-float(r['oc_seconds']))<1e-5
        p=[r for r in group if r['type']=='p']
        s=[r for r in group if r['type']=='s']
        assert len(p)==int(target['n_p']) and len(s)==int(target['n_s'])
        if len(p)<7:
            assert tic not in flags
            continue
        x,y,e=np.array([[float(r[k]) for k in ['cycle','oc_seconds','err_seconds']] for r in p]).T
        e=np.hypot(e,5)
        span=np.ptp(x)*float(target['period'])
        x=(x-x.mean())/np.ptp(x)
        freqs=np.arange(.5,max(1.,span/90.)+.00001,.025)
        phase=2*np.pi*freqs[:,None]*x
        def regress(mask):
            u=x[mask]
            v=y[mask]/e[mask]
            def chi(*columns):
                A=np.stack(np.broadcast_arrays(np.ones(len(u)),u,*columns),axis=-1)/e[mask,None]
                coeff=np.linalg.solve(A.swapaxes(-1,-2)@A,(A.swapaxes(-1,-2)@v)[...,None])
                return np.min(np.sum((v-(A@coeff)[...,0])**2,axis=-1))
            ll=chi()
            ph=phase[:,mask]
            return ll-chi(u*u)-np.log(len(u)),ll-chi(np.sin(ph),np.cos(ph))-3*np.log(len(u))
        q,h=regress(np.ones(len(p),bool))
        qm,hm=np.min([regress(np.arange(len(p))!=j) for j in range(len(p))],axis=0)
        np.testing.assert_allclose([q,h,qm,hm],[float(target[k]) for k in
            ('quad','sine','quad_min','sine_min')],rtol=1.e-6,atol=1.e-5)
        ok=np.ptp(y)>=5*np.median(e) and ((q>20 and qm>10) or (h>20 and hm>10))
        assert ok==(tic in flags)
        if ok:
            f=flags[tic]
            assert float(f['delta_bic'])>20
            np.testing.assert_allclose([float(f['peak_to_peak_s']),float(f['median_err_s'])],
                                      [np.ptp(y),np.median(e)])
            pairs=[(float(a['oc_seconds']),float(b['oc_seconds'])) for a in p for b in s
                   if a['sector']==b['sector']]
            expected='U'
            if len(pairs)>=2:
                r=np.corrcoef(np.array(pairs).T)[0,1]
                assert abs(float(f['r_ps'])-r)<1.e-9
                if r>.7 and len(pairs)>=7: expected='T'
                if r<-.5: expected='A'
            assert expected==f['class']
    print('Products',len(items),'timings',len(ts),Counter(r['type'] for r in ts),
          'eclipses',sum(int(r['n_eclipses']) for r in ts))
    print('Timed',len({r['tic'] for r in ts}),'testable',sum(int(r['n_p'])>=7 for r in diag),
          'flags',Counter(r['class'] for r in flags.values()))
    print('Failure stages',Counter(r['stage'] for r in failed))
    print('PASS')
if __name__=='__main__': verify()
