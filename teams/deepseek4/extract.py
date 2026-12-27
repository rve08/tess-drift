"""download planned TESS light curves one at a time (3 threads), extract small compressed arrays, drop raw FITS."""
import os, sys, io, json, time, threading, traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import requests

TEAM = os.path.abspath('teams/deepseek4')
sys.path.insert(0, os.path.join(TEAM, 'pylibs'))
sys.path.insert(0, TEAM)
from astropy.io import fits
from qlp_time import true_time, bary

BAD = set([14, 15, 80, 85, 99, 100, 101, 102, 103, 104])
LCROOT = os.path.join(TEAM, 'lc')
os.makedirs(LCROOT, exist_ok=True)
URL = 'https://mast.stsci.edu/api/v0.1/Download/file'

info = pd.read_csv(os.path.join(TEAM, 'star_info.csv'), dtype={'tic': str})
coords = {}
for _, r in info.dropna(subset=['tic', 'ra', 'dec']).iterrows():
    coords[str(r['tic'])] = (float(r['ra']), float(r['dec']))

lock = threading.Lock()
stats = {'bytes': 0, 'ok': 0, 'fail': 0}


def extract(row, nbytes):
    tic = str(row['tic']).replace('.0', '')
    sector = int(row['sector'])
    prov = str(row['provenance_name'])
    outdir = os.path.join(LCROOT, tic)
    os.makedirs(outdir, exist_ok=True)
    dest = os.path.join(outdir, f's{sector:04d}_{prov.lower()}.npz')
    if os.path.exists(dest):
        return dict(tic=tic, sector=sector, prov=prov, status='cached', bytes=0)
    url = 'https://mast.stsci.edu/api/v0.1/Download/file'
    last = None
    for k in range(4):
        try:
            r = requests.get(url, params={'uri': row['dataURL']}, timeout=(20, 180))
            if r.status_code != 200:
                raise RuntimeError('http %d' % r.status_code)
            c = r.content
            if not c.startswith(b'SIMPLE  =') or len(c) % 2880 != 0:
                raise RuntimeError('not fits: ' + repr(c[:80]))
            h = fits.open(io.BytesIO(c), memmap=False)
            d = h[1].data
            names = list(d.names)
            t = np.asarray(d['TIME'], dtype=float)
            flux = np.asarray(d['SAP_FLUX'], dtype=float)
            qual = np.asarray(d['QUALITY']).astype(np.int64)
            cad = np.asarray(d['CADENCENO'], dtype=float) if 'CADENCENO' in names else None
            if 'SAP_FLUX_ERR' in names:
                err = np.asarray(d['SAP_FLUX_ERR'], dtype=float)
            elif 'KSPSAP_FLUX_ERR' in names:
                err = np.asarray(d['KSPSAP_FLUX_ERR'], dtype=float)
            else:
                err = np.zeros(len(t))
            crowdsap = float(h[1].header.get('CROWDSAP') or 1.0) if 'CROWDSAP' in h[1].header else np.nan
            h.close()
            q = (qual & ~4096) == 0
            good = np.isfinite(t) & np.isfinite(flux) & (flux > 0) & q
            t = t[good]; flux = flux[good]
            err = np.where(np.isfinite(err[good]) & (err[good] > 0), err[good], 0.0)
            cad = cad[good] if cad is not None else None
            if len(t) < 50:
                raise RuntimeError('only %d good points' % len(t))
            if prov == 'QLP' and sector in BAD and cad is not None:
                t = true_time(sector, cad, *coords[tic])
            elif prov == 'QLP' and sector == 105:
                tt = np.where(np.isfinite(t), t, 4220.0)
                t = t + bary(tt, *coords[tic]) / 86400.0
            o = np.argsort(t)
            t, flux, err = t[o], flux[o], err[o]
            med = float(np.median(flux))
            flux = flux / med
            err = err / med
            dt = float(np.median(np.diff(t)))
            if not np.isfinite(dt) or dt <= 0:
                raise RuntimeError('bad cadence')
            bs = max(1, int(round(600.0 / 86400.0 / dt)))
            g = np.r_[0, np.cumsum(np.diff(t) > 3.0 * dt)]
            t2, f2, e2 = [], [], []
            for gi in np.unique(g):
                a = t[g == gi]; b = flux[g == gi]; ee = err[g == gi]
                m = (len(a) // bs) * bs
                if m == 0:
                    continue
                A = a[:m].reshape(-1, bs); B = b[:m].reshape(-1, bs); E = ee[:m].reshape(-1, bs)
                t2.append(A.mean(1)); f2.append(np.median(B, axis=1))
                e2.append(np.sqrt(np.sum(E * E, axis=1)) / bs)
            t2 = np.concatenate(t2); f2 = np.concatenate(f2); e2 = np.concatenate(e2)
            np.savez_compressed(dest, t=t2.astype(np.float32), flux=f2.astype(np.float32),
                                err=e2.astype(np.float32), sector=np.int16(sector),
                                cadence=np.float32(bs * dt), prov=np.array(prov),
                                crowdsap=np.float32(crowdsap))
            with lock:
                stats['bytes'] += len(c)
                stats['ok'] += 1
            return dict(tic=tic, sector=sector, prov=prov, status='ok', bytes=len(c), cadence=bs * dt,
                        crowdsap=crowdsap, npts=len(t2))
        except Exception as e:
            last = repr(e)[:200]
            time.sleep(1.5 * (k + 1))
    with lock:
        stats['fail'] += 1
    return dict(tic=tic, sector=sector, prov=prov, status='failed', bytes=0, error=last)


def main():
    plans = sys.argv[1:]
    if not plans:
        print('usage: extract.py plan1.csv [plan2.csv ...]')
        sys.exit(1)
    frames = []
    for p in plans:
        d = pd.read_csv(p, dtype={'tic': str})
        d['tic'] = d['tic'].str.replace(r'\.0$', '', regex=True)
        frames.append(d)
    plan = pd.concat(frames, ignore_index=True).drop_duplicates(['tic', 'sector'], keep='first')
    print('plan rows', len(plan), 'tics', plan.tic.nunique(), flush=True)
    t0 = time.time()
    recs = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(extract, row, None) for _, row in plan.iterrows()]
        for i, f in enumerate(as_completed(futs)):
            try:
                rec = f.result()
            except Exception:
                print('FUT FAIL', traceback.format_exc()[:500], flush=True)
                continue
            recs.append(rec)
            if rec['status'] == 'failed':
                print('FAIL', rec, flush=True)
            if (i + 1) % 25 == 0:
                print(i + 1, len(plan), 'ok', stats['ok'], 'fail', stats['fail'], 'MB', round(stats['bytes'] / 1e6, 1),
                      'elapsed', round(time.time() - t0, 1), flush=True)
    log = pd.DataFrame(recs)
    log.to_csv(os.path.join(TEAM, 'download_log_' + os.path.basename(plans[0]).replace('.csv', '') + '.csv'), index=False)
    print('DONE', stats, 'elapsed', round(time.time() - t0, 1), flush=True)


if __name__ == '__main__':
    main()
