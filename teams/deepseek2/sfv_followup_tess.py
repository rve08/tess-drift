"""64-ds2-a: TESS check of the best-15 faint visits at the same outer-orbit phase.

Loads the 5 downloaded QLP light curves + the 4 shared light curves found in other teams'
caches (deepseek QLP FITS for 210325050; deepseek4 npz for 289335451, 184312567, 301014606).
For each star: subtract a 4-harmonic pair-phase Fourier + linear trend, then compare the
mean residual inside the outer line-up window (2 sigma + 0.5 d from the same orbit / draws)
with the mean outside (T positive = fainter in window)."""
from __future__ import annotations

import glob
import pathlib
import re

import numpy as np
import pandas as pd
from astropy.io import fits

import sfv_lib as L

TEAM = L.TEAM
OUT = L.OUT
TOP = pd.read_csv(OUT / 'sfv_best15.csv')
DATES = pd.read_csv(OUT / 'gaia_dates_1554.csv').set_index('gaia_dr4')
ORB = pd.read_csv(OUT / 'nss_orbit_all.csv')
SHARED = {
    210325050: ('qlp', 'teams/deepseek/cache/turning_orbits/qlp/*210325050*'),
    289335451: ('npz', 'teams/deepseek4/lc/289335451/*.npz'),
    184312567: ('npz', 'teams/deepseek4/lc/184312567/*.npz'),
    301014606: ('npz', 'teams/deepseek4/lc/301014606/*.npz'),
}


def load_sector_qlp(path):
    h = fits.open(path)
    d = h[1].data
    names = list(d.columns.names)
    t = np.asarray(d['TIME'], float)
    q = np.asarray(d['QUALITY'], int)
    fcol = 'KSPSAP_FLUX' if 'KSPSAP_FLUX' in names else ('DET_FLUX' if 'DET_FLUX' in names else 'SAP_FLUX')
    ecol = 'KSPSAP_FLUX_ERR' if 'KSPSAP_FLUX_ERR' in names else ('DET_FLUX_ERR' if 'DET_FLUX_ERR' in names else 'SAP_FLUX_ERR')
    f = np.asarray(d[fcol], float)
    e = np.asarray(d[ecol], float)
    h.close()
    m = f > 0
    good = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (e > 0) & m & (q == 0)
    if good.sum() < 10:
        # fall back: do not use quality, but still finite
        good = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (e > 0) & m
    return t[good], f[good], e[good]


def load_sector_npz(path):
    z = np.load(path, allow_pickle=True)
    t = np.asarray(z['t'], float)
    f = np.asarray(z['flux'], float)
    e = np.asarray(z['err'], float)
    good = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (e > 0) & (f > 0)
    return t[good], f[good], e[good]


def build_lightcurve(tic):
    """returns t, mag (normalized per sector), sector id array."""
    ts, ms, secs = [], [], []
    if tic in SHARED:
        kind, pat = SHARED[tic]
        files = sorted(glob.glob(pat))
        if not files:
            return None
        for path in files:
            if kind == 'qlp':
                t, f, e = load_sector_qlp(path)
                sec = int(re.search(r'_s(\d{4})-', path).group(1)) if re.search(r'_s(\d{4})-', path) else 0
            else:
                t, f, e = load_sector_npz(path)
                sec = int(np.load(path, allow_pickle=True)['sector'])
            if len(t) < 10:
                continue
            m = -2.5 * np.log10(f / np.median(f))
            ts.append(t); ms.append(m); secs.append(np.full(len(t), sec))
    else:
        files = sorted(glob.glob(str(OUT / 'sfv_tess' / str(tic) / '*.fits')))
        if not files:
            return None
        for path in files:
            t, f, e = load_sector_qlp(path)
            if len(t) < 10:
                continue
            mm = re.search(r'_s(\d{4})-', path)
            sec = int(mm.group(1)) if mm else 0
            m = -2.5 * np.log10(f / np.median(f))
            ts.append(t); ms.append(m); secs.append(np.full(len(t), sec))
    if not ts:
        return None
    t = np.concatenate(ts); m = np.concatenate(ms); sec = np.concatenate(secs)
    # subtract per-sector median
    for s in np.unique(sec):
        k = sec == s
        m[k] -= np.median(m[k])
    return t, m, sec


def get_orbit(tic):
    r = DATES[DATES.tic == tic].iloc[0]
    sid = int(r.name)
    g = ORB[ORB.source_id == sid]
    gg = g[g.solution_type == r.orbit_type]
    if len(gg) == 0:
        gg = g
    orow = gg.iloc[np.argmin(np.abs(gg.period.values - r.P))]
    return r, orow


def main():
    rng = np.random.default_rng(20261226)
    rows = []
    for _, tp in TOP.iterrows():
        tic = int(tp.tic)
        got = build_lightcurve(tic)
        if got is None:
            continue
        t, m, sec = got
        r, orow = get_orbit(tic)
        P, e, om, Tp, Pd, ed, omd, Tpd = L.sample_params(orow, rng)
        Ppair = float(r.pair_lap_d)
        phi = ((t - Tp) / Ppair) % 1.0
        res, s, nk = L.fit_resid(t, m, phi, None)
        u, tc, sig, du90, du270, use270 = L.phase_geometry(t, P, e, om, Tp, Pd, ed, omd, Tpd)
        inw = np.abs(t - tc) < 2 * sig + 0.5
        nin = int(inw.sum()); nout = int((~inw).sum())
        rec = dict(tic=tic, sample='TESS', n=len(t), n_sectors=len(np.unique(sec)),
                   sectors=' '.join(str(x) for x in np.unique(sec)),
                   n_in=nin, n_out=nout, med_sigma_d=float(np.median(sig)),
                   scatter_mag=float(s), n_kept_fit=int(nk),
                   n_cycles=int(len(np.unique(np.round(tc, 2)))))
        if nin >= 20 and nout >= 100:
            rec['depth_mag'] = float(res[inw].mean() - res[~inw].mean())
            rec['T'] = float(rec['depth_mag'] / (s * np.sqrt(1 / nin + 1 / nout)))
        else:
            rec['depth_mag'] = np.nan; rec['T'] = np.nan
        # narrow window +-0.5 d (dip duration, no orbit error), if any
        inw2 = np.abs(t - tc) < 0.5
        n2 = int(inw2.sum())
        nout2 = len(t) - n2
        rec['n_in_narrow'] = n2
        if n2 >= 10 and nout2 >= 100:
            rec['depth_narrow_mag'] = float(res[inw2].mean() - res[~inw2].mean())
            rec['T_narrow'] = float(rec['depth_narrow_mag'] / (s * np.sqrt(1 / n2 + 1 / nout2)))
        else:
            rec['depth_narrow_mag'] = np.nan; rec['T_narrow'] = np.nan
        # per-conjunction look: best (most positive) narrow window among covered conjunctions
        # (same window as Gaia: +- (2 sigma + 0.5) d)
        rows.append(rec)
        print(tic, 'n', len(t), 's', rec['sectors'], 'nin', nin, 'depth %.4f' % (rec['depth_mag'] if np.isfinite(rec['depth_mag']) else np.nan),
              'T %.2f' % (rec['T'] if np.isfinite(rec['T']) else np.nan), 'T_narrow %.2f' % (rec['T_narrow'] if np.isfinite(rec['T_narrow']) else np.nan),
              flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / 'sfv_tess_followup.csv', index=False)
    print('saved', out.shape)


if __name__ == '__main__':
    main()
