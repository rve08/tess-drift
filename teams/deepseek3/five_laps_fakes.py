"""Joint lap fits + 300 permutation fake series for job 26-ds2-b-five-laps.

usage: python five_laps_fakes.py [tic ...] [--nfake 300]
For each star: real fit (same grids as five_laps_fitlib.fit_laps),
300 fakes with y of pair A and pair B independently permuted (same times,
errors, baselines), identical grid search, then refinement of each fake's
best grid point.  Saves after every star.
"""
import sys
import time
import os
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import five_laps_fitlib as F

TEAM = os.path.dirname(os.path.abspath(__file__))
PGRID = np.geomspace(40.0, 6000.0, 140)
EGRID = np.linspace(0.0, 0.85, 18)
PHIGRID = np.linspace(0.0, 2 * np.pi, 24, endpoint=False)
TICS = ['271186951', '414475823', '466187603', '29046597', '458740670']


def prepare(df, tic):
    gs = {}
    t0 = None
    for pair in 'AB':
        g, d = F.prepare_pair(df, tic, pair, t0=t0)
        if t0 is None and len(g):
            t0 = float(np.mean(g.t_ref))
        gs[pair] = (g, d)
    pairdata = {}
    for pair in 'AB':
        g, d = gs[pair]
        d['B'] = F.build_baseline(d['t'], d['is_tess'], d['is_v'], t0)
        d['t0'] = t0
        pairdata[pair] = d
    return pairdata


def fake_grid(pairdata, Yf, Pgrid, EGRID, PHIGRID):
    """chi2 for F fake series on the same (P,e,phi) grid, vectorised."""
    pairs = list(pairdata.keys())
    prep = {}
    for p in pairs:
        d = pairdata[p]
        sw = 1.0 / d['sig']
        Q, _ = np.linalg.qr(d['B'] * sw[:, None])
        yw = Yf[p] * sw[None, :]
        yp = yw - (yw @ Q) @ Q.T
        sser = np.sum(yp ** 2, axis=1)
        prep[p] = (d, Q, sw, yp, sser)
    nP, ne, nphi = len(Pgrid), len(EGRID), len(PHIGRID)
    Fn = Yf[pairs[0]].shape[0]
    best = np.full(Fn, np.inf)
    best_idx = np.zeros((Fn, 3), int)
    for ip, P in enumerate(Pgrid):
        tot = None
        for p in pairs:
            d, Q, sw, yp, sser = prep[p]
            t = d['t']
            xbase = 2.0 * np.pi * (t - d['t0'])
            M = PHIGRID[None, :, None] + xbase[None, None, :] / P
            e = EGRID[:, None, None]
            E = F.kepler_E(M, e)
            b1 = (np.cos(E) - e) * sw[None, None, :]
            b2 = (np.sqrt(1.0 - e * e) * np.sin(E)) * sw[None, None, :]
            Bm = np.stack([b1, b2], axis=-1)
            Bm = Bm - np.einsum('ni,...ij->...nj', Q, np.einsum('ni,...nj->...ij', Q, Bm))
            h11 = np.einsum('...i,...i->...', Bm[..., 0], Bm[..., 0])
            h22 = np.einsum('...i,...i->...', Bm[..., 1], Bm[..., 1])
            h12 = np.einsum('...i,...i->...', Bm[..., 0], Bm[..., 1])
            det = h11 * h22 - h12 * h12
            Mc = ne * nphi
            v1 = Bm[..., 0].reshape(Mc, len(t)) @ yp.T
            v2 = Bm[..., 1].reshape(Mc, len(t)) @ yp.T
            c2 = sser[None, :] - (h22.reshape(Mc, 1) * v1 * v1
                                  - 2 * h12.reshape(Mc, 1) * v1 * v2
                                  + h11.reshape(Mc, 1) * v2 * v2) / det.reshape(Mc, 1)
            c2r = c2.reshape(ne, nphi, Fn)
            tot = c2r if tot is None else tot + c2r
        flat = tot.reshape(-1, Fn)
        j = np.argmin(flat, axis=0)
        mn = flat[j, np.arange(Fn)]
        upd = mn < best
        best[upd] = mn[upd]
        best_idx[upd] = np.column_stack([np.full(upd.sum(), ip),
                                         j[upd] // nphi, j[upd] % nphi])
    return best, best_idx


def run_star(tic, nfake=300, seed=20261225):
    t0 = time.time()
    df = pd.read_csv(os.path.join(TEAM, f'five_laps_times_{tic}.csv'), dtype={'tic': str})
    pairdata = prepare(df, tic)
    # real fit (exactly the fit_laps path)
    out, _, total = F.fit_laps(df, tic, PGRID, EGRID, PHIGRID, verbose=False)
    chibase_real = sum(F.chi2_base(pairdata[p])[0] for p in 'AB')
    grid_real = float(total.min())
    real = dict(tic=tic, n_A=pairdata['A']['n'], n_B=pairdata['B']['n'],
                chi2_base=chibase_real, chi2_best=out['chi2_best'],
                dchi2=out['dchi2'], dchi2_grid=chibase_real - grid_real,
                P=out['P'], P_err=out['P_err'], e=out['e'], e_err=out['e_err'],
                phi=out['phi'], chi2_red=out['chi2_red'],
                alt_P=out['alt_P'], alt_e=out['alt_e'],
                alt_chi2=out['alt_chi2'], alt_gap=out['alt_chi2'] - out['chi2_best'],
                grid_best=grid_real)
    # Fake series (corrected null, see rule_five_laps_addendum2.md):
    # permute the residuals about each pair's fitted linear baseline
    # (constant + slope + TESS/V offsets), keeping times, errors and the
    # baseline fixed.  A first try permuting raw delays while holding the
    # errors fixed failed because the error bars are very heteroscedastic
    # (large delays carry large errors); shuffling raw values gave fakes
    # with much larger baseline chi2 than the real data.  Permuting the
    # (value,error) pairs together is the Round-4 convention, but makes
    # the weights differ per fake and is expensive; the residual
    # permutation is the heteroscedastic-safe equivalent around the
    # baseline null.
    rng = np.random.default_rng(seed + int(tic))
    Yf = {}
    for p in 'AB':
        d = pairdata[p]
        y = d['y']
        w = 1.0 / d['sig']
        co, *_ = np.linalg.lstsq(d['B'] * w[:, None], y * w, rcond=None)
        y0 = d['B'] @ co
        resid = y - y0
        z = resid / d['sig']
        Yf[p] = np.stack([y0 + d['sig'] * rng.permutation(z) for _ in range(nfake)])
    t1 = time.time()
    best_grid, best_idx = fake_grid(pairdata, Yf, PGRID, EGRID, PHIGRID)
    print(f'{tic}: fake grid done in {time.time()-t1:.1f}s; real dchi2={out["dchi2"]:.1f}',
          flush=True)
    # fake baseline chi2
    base_f = np.zeros(nfake)
    for p in 'AB':
        d = pairdata[p]
        sw = 1.0 / d['sig']
        Q, _ = np.linalg.qr(d['B'] * sw[:, None])
        yw = Yf[p] * sw[None, :]
        yp = yw - (yw @ Q) @ Q.T
        base_f += np.sum(yp ** 2, axis=1)
    dchi2_grid_f = base_f - best_grid
    # refine each fake from its best grid point
    t2 = time.time()
    rows = []
    for f in range(nfake):
        ip, ie, iph = best_idx[f]
        pf = {}
        for p in 'AB':
            d = dict(pairdata[p])
            d['y'] = Yf[p][f]
            pf[p] = d
        r = F.refine_joint(pf, PGRID[ip], EGRID[ie], PHIGRID[iph])
        if r is None:
            rows.append(dict(fake=f, gridP=PGRID[ip], gride=EGRID[ie], gridphi=PHIGRID[iph],
                             chi2_base=base_f[f], best_grid=best_grid[f],
                             dchi2_grid=dchi2_grid_f[f], chi2_ref=np.nan,
                             dchi2_ref=np.nan, P=np.nan, e=np.nan, phi=np.nan))
        else:
            rows.append(dict(fake=f, gridP=PGRID[ip], gride=EGRID[ie], gridphi=PHIGRID[iph],
                             chi2_base=base_f[f], best_grid=best_grid[f],
                             dchi2_grid=dchi2_grid_f[f], chi2_ref=r['chi2'],
                             dchi2_ref=base_f[f] - r['chi2'], P=r['P'], e=r['e'],
                             phi=r['phi']))
        if (f + 1) % 50 == 0:
            print(f'   {tic} refined {f+1}/{nfake} ({time.time()-t2:.0f}s)', flush=True)
    ff = pd.DataFrame(rows)
    ff.to_csv(os.path.join(TEAM, f'five_laps_fakes_{tic}.csv'), index=False)
    n_ge = int((ff.dchi2_ref >= out['dchi2']).sum())
    n_ge_grid = int((ff.dchi2_grid >= real['dchi2_grid']).sum())
    summ = dict(tic=tic, nfake=nfake, n_ge_ref=n_ge, p_ref=n_ge / nfake,
                n_ge_grid=n_ge_grid, p_grid=n_ge_grid / nfake,
                fake_dchi2_ref_median=float(ff.dchi2_ref.median()),
                fake_dchi2_ref_p95=float(ff.dchi2_ref.quantile(0.95)),
                fake_dchi2_ref_max=float(ff.dchi2_ref.max()),
                fake_dchi2_grid_median=float(ff.dchi2_grid.median()),
                fake_dchi2_grid_p95=float(ff.dchi2_grid.quantile(0.95)),
                fake_dchi2_grid_max=float(ff.dchi2_grid.max()),
                seconds=round(time.time() - t0, 1))
    print(f'{tic}: p_ref={n_ge}/{nfake}={n_ge/nfake:.3f} p_grid={n_ge_grid}/{nfake}='
          f'{n_ge_grid/nfake:.3f}; fake med {summ["fake_dchi2_ref_median"]:.1f}, '
          f'p95 {summ["fake_dchi2_ref_p95"]:.1f}, max {summ["fake_dchi2_ref_max"]:.1f}; '
          f'{summ["seconds"]}s', flush=True)
    # update summary CSVs one star at a time
    fpath = os.path.join(TEAM, 'five_laps_fakes_summary.csv')
    if os.path.exists(fpath):
        old = pd.read_csv(fpath)
        old = old[old.tic.astype(str) != tic]
        summ_df = pd.concat([old, pd.DataFrame([summ])], ignore_index=True)
    else:
        summ_df = pd.DataFrame([summ])
    summ_df.to_csv(fpath, index=False)
    rpath = os.path.join(TEAM, 'five_laps_fits.csv')
    if os.path.exists(rpath):
        oldr = pd.read_csv(rpath)
        oldr = oldr[oldr.tic.astype(str) != tic]
        real_df = pd.concat([oldr, pd.DataFrame([real])], ignore_index=True)
    else:
        real_df = pd.DataFrame([real])
    real_df.to_csv(rpath, index=False)
    return real, summ


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    nfake = 300
    for a in sys.argv[1:]:
        if a.startswith('--nfake'):
            nfake = int(a.split('=')[1] if '=' in a else a.split()[0]) if '=' in a or ' ' in a else nfake
    tics = args or TICS
    for tic in tics:
        run_star(tic, nfake=nfake)


if __name__ == '__main__':
    main()
