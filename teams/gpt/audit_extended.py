"""Audit extension products without retuning or rerunning the fits."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv, json, sys
from extended import cache, stars, fetch, checkpoint, fingerprint, base, clean, ids
import numpy as np

def table(name):
    with (base/(name+'_extended.csv')).open(newline='') as f:
        return list(csv.DictReader(f))

def verify_one(tic):
    rows,failures,d,events=json.loads(checkpoint(tic).read_bytes())
    assert tic==d['tic'] and all(row['tic']==tic for row in rows)
    assert all(f[0]==tic and f[-1] for f in failures)
    counts=Counter((k,j) for _,k,j,*_ in events)
    p={}; s={}
    for row in rows:
        k=row['type']; j=row['sector']
        assert 0<row['n_eclipses']<=counts[k,j]
        expected=row['cycle']*d['period']+d[k]
        assert abs((row['time_btjd']-expected)*86400-row['oc_seconds'])<1e-5
        (p if k=='p' else s)[j]=row
    assert (len(p),len(s))==(d['n_p'],d['n_s'])
    if len(p)<7:
        assert not d['flag'] and any(f[3]=='eligibility' for f in failures)
        return
    x=np.array([r['cycle'] for r in p.values()])*d['period']
    y=np.array([r['oc_seconds'] for r in p.values()])
    err=np.hypot([r['err_seconds'] for r in p.values()],5)
    span=np.ptp(x)
    x=(x-x.mean())/span
    f=np.arange(.5,max(1.,span/90.)+.00001,.025)
    phase=2*np.pi*f[:,None]*x
    # Compare against direct weighted regression on all basis columns.
    def scores(keep):
        t=x[keep]
        z=y[keep]/err[keep]
        def chi(*columns):
            design=np.stack(np.broadcast_arrays(np.ones(len(t)),t,*columns),axis=-1)/err[keep,None]
            q=np.linalg.qr(design,mode='reduced')[0]
            fit=q@((q.swapaxes(-1,-2)@z)[...,None])
            return np.min(np.sum((z-fit[...,0])**2,axis=-1))
        null=chi()
        a=phase[:,keep]
        return null-chi(t*t)-np.log(len(t)),null-chi(np.sin(a),np.cos(a))-3*np.log(len(t))
    q,h=scores(np.ones(len(x),bool))
    qm,hm=np.min([scores(np.arange(len(x))!=j) for j in range(len(x))],axis=0)
    np.testing.assert_allclose([q,h,qm,hm],[d[k] for k in ('quad','sine','quad_min','sine_min')],
                               rtol=1e-6,atol=1e-5)
    passing=[a for a,b in [(q,qm),(h,hm)] if a>20 and b>10]
    assert (bool(passing) and np.ptp(y)>=5*np.median(err))==d['flag']
    if not d['flag']: return
    np.testing.assert_allclose([max(passing),np.ptp(y),np.median(err)],
                               [d[k] for k in ('delta_bic','peak_to_peak_s','median_err_s')])
    both=sorted(p.keys()&s.keys())
    label='U'
    if len(both)>=2:
        corr=np.corrcoef([[a[j]['oc_seconds'] for j in both] for a in (p,s)])[0,1]
        assert abs(corr-d['r_ps'])<1e-10
        if corr>.7 and len(both)>=7: label='T'
        if corr<-.5: label='A'
    assert label==d['class']

def verify(partial=False):
    assert json.loads((cache/'pilot_code.json').read_bytes())==fingerprint()
    obs=defaultdict(set)
    for o in fetch.products():
        obs[o['target_name']].add(o['sequence_number'])
    finished=[r['tic'] for r in stars if checkpoint(r['tic']).exists()]
    if not partial:
        assert set(finished)==ids
        assert not list(cache.rglob('*.fits'))
    expected=defaultdict(list)
    sector_count=0
    for tic in finished:
        rows,failures,d,events=json.loads(checkpoint(tic).read_bytes())
        rejected={int(f[2]) for f in failures if f[2] and f[3] in ('input','download')}
        assert len(obs[tic]-rejected)==d['sectors']
        if not obs[tic]:
            assert any(f[3]=='input' for f in failures)
        assert all(r['sector'] in obs[tic]-rejected for r in rows)
        assert rows or failures
        sector_count+=d['sectors']
        expected['times'].extend(rows)
        expected['failed'].extend(failures)
        expected['events'].extend(events)
        expected['diagnostics'].append(d)
        if d['flag']: expected['flags'].append(d)
    if not partial:
        for name in ('times','flags','failed','events','diagnostics'):
            actual=table(name)
            assert len(actual)==len(expected[name])
            for row,raw in zip(actual,expected[name]):
                if isinstance(raw,dict): raw=[raw.get(k) for k in row]
                assert list(row.values())==['' if v is None else str(v) for v in raw], (row,raw)
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(verify_one,finished))
    print('Processed',len(finished),'validated sectors',sector_count)
    print('Timed',len({r['tic'] for r in expected['times']}),'rows',len(expected['times']),
          'eclipses',sum(r['n_eclipses'] for r in expected['times']))
    print('Testable',sum(d['n_p']>=7 for d in expected['diagnostics']),
          'flags',Counter(r['class'] for r in expected['flags']))
    print('Failures',Counter(f[3] for f in expected['failed']))
    print('PASS')
if __name__=='__main__': verify('--partial' in sys.argv)
