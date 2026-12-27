"""For a few stars: fetch TESS light curves (SPOC 120 s, else TESS-SPOC / QLP full-frame), and test which periods really eclipse.
usage: quadcheck.py TIC:P1,P2,... ..."""
import sys, os, io, re, json, time, warnings, numpy as np, requests
warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from scipy.ndimage import median_filter
OUT = '/home/claude/tess-drift/bulk/lc'; os.makedirs(OUT, exist_ok=True)


def products(tic):
    from astroquery.mast import Observations
    for k in range(6):
        try:
            o = Observations.query_criteria(target_name=str(tic), dataproduct_type='timeseries', obs_collection=['TESS', 'HLSP'])
            break
        except Exception as e:
            err = e; time.sleep(4 * (k + 1))
    else:
        raise err
    r = {}
    for p, u, s in zip(o['provenance_name'], o['dataURL'], o['sequence_number']):
        u = str(u)
        if p in ('SPOC', 'TESS-SPOC', 'QLP') and u.endswith('.fits') and 'fast' not in u and '_dvt' not in u:
            r.setdefault(int(s), {})[p] = u
    return r


def one(a):
    s, p, u = a
    for k in range(5):
        try:
            r = requests.get('https://mast.stsci.edu/api/v0.1/Download/file', params={'uri': u}, timeout=90); r.raise_for_status()
            h = fits.open(io.BytesIO(r.content)); d = h[1].data; n = d.columns.names
            f = d['PDCSAP_FLUX'] if 'PDCSAP_FLUX' in n else (d['SAP_FLUX'] if p == 'QLP' else d[n[1]])
            q = (d['QUALITY'] == 0) if 'QUALITY' in n else np.ones(len(f), bool)
            q &= np.isfinite(f) & np.isfinite(d['TIME'])
            f = f[q].astype(float); return s, p, d['TIME'][q].astype(float), f / np.nanmedian(f)
        except Exception as e:
            err = e; time.sleep(3)
    return None


def get(tic, nmax=30):
    fn = f'{OUT}/{tic}.npz'
    if os.path.exists(fn): return dict(np.load(fn, allow_pickle=False))
    P = products(tic); L = []
    for s in sorted(P):
        for p in ('SPOC', 'TESS-SPOC', 'QLP'):
            if p in P[s]: L.append((s, p, P[s][p])); break
    with ThreadPoolExecutor(4) as ex: R = [r for r in ex.map(one, L[:nmax]) if r and len(r[2]) > 300]
    if not R: return {}
    z = dict(t=np.concatenate([r[2] for r in R]), f=np.concatenate([r[3] for r in R]), s=np.concatenate([np.full(len(r[2]), r[0]) for r in R]),
             prov=np.array(['%d:%s' % (r[0], r[1]) for r in R]))
    np.savez(fn, **z); return z


def flat(z, win=1.0):
    """10-minute bins, slow trends removed with a running upper level (keeps eclipses)"""
    T, F, S = [], [], []
    for s in np.unique(z['s']):
        m = z['s'] == s; t, f = z['t'][m], z['f'][m]; k = np.floor((t - t[0]) * 144).astype(int); n = np.bincount(k); b = n > 0
        tb = (np.bincount(k, t)[b] / n[b]); fb = np.array([np.median(x) for x in np.split(f, np.cumsum(n[b])[:-1])])
        T.append(tb); F.append(fb); S.append(np.full(len(tb), s))
    return np.concatenate(T), np.concatenate(F), np.concatenate(S)


if __name__ == '__main__':
    sys.path.insert(0, '/home/claude/tess-drift/claude')
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    for a in sys.argv[1:]:
        tic, ps = a.split(':'); ps = [float(x) for x in ps.split(',')]
        try: z = get(tic)
        except Exception as e: print(tic, 'ERR', repr(e)[:200]); continue
        if not z: print(tic, 'no data'); continue
        print(tic, 'sectors', ' '.join(z['prov']))
        t, f, s = flat(z); S = np.unique(s)
        fig, ax = plt.subplots(2 + len(ps), 1, figsize=(16, 4 * (2 + len(ps))))
        for i, q in enumerate(S[[0, len(S) // 2]] if len(S) > 1 else S[[0]]):
            m = s == q; ax[i].plot(t[m], f[m], '.', ms=3); ax[i].set_title('TIC %s sector %d' % (tic, q))
        for i, p in enumerate(ps):
            for j, q in enumerate(S):
                m = s == q; ax[2 + i].plot(((t[m] / p) % 1), f[m] + 0.0 * j, '.', ms=2)
            ax[2 + i].set_title('folded at %.5f d' % p); ax[2 + i].set_ylim(np.percentile(f, .1), np.percentile(f, 99.9))
        fig.tight_layout(); fig.savefig(f'{OUT}/{tic}.png', dpi=50); plt.close(fig)
