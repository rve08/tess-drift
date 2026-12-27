"""62-ds-a: own primary/secondary eclipse times of the inner pair (step 3).

Empirical folded template + per-eclipse time-shift fit.  The eclipses of the
third star (s54, s81) are masked so they cannot pull the pair timing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import dm_sge_fold as F

TEAM, OUT = F.TEAM, F.OUT
SECTORS = F.SECTORS
P_INI, T0_INI = 2.77532231, 1683.87546

# absolute-time windows of the third-star dips (own-light measurement below)
DIP_MASK = {
    54: [(2790.04, 2790.33), (2790.88, 2791.13)],
    81: [(3525.41, 3525.58), (3526.30, 3526.45)],
}


def get_sector(sec, ap="f2", mask="02048"):
    t, y = F.load_own(sec, ap, mask)
    # baseline from out-of-eclipse phase ranges (initial ephemeris is good to 1e-4)
    ph = ((t - T0_INI) / P_INI) % 1.0
    oot = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
    base = np.median(y[oot])
    y = y / base
    for lo, hi in DIP_MASK.get(sec, []):
        m = (t > lo) & (t < hi)
        t, y = t[~m], y[~m]
    ph = ((t - T0_INI) / P_INI) % 1.0
    oot = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
    sig = 1.4826 * np.median(np.abs(y[oot] - np.median(y[oot])))
    return t, y, sig


def make_template(data, P, T0, nb=800, exclude_kind=None):
    ts, ys = [], []
    for sec in SECTORS:
        t, y, sig = data[sec]
        ph = ((t - T0) / P) % 1.0
        ts.append(ph); ys.append(y)
    ph = np.concatenate(ts); y = np.concatenate(ys)
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    prof = np.full(nb, np.nan)
    for i in range(nb):
        m = bi == i
        if m.sum() >= 3:
            prof[i] = np.median(y[m])
    good = np.isfinite(prof)
    prof = np.interp(np.arange(nb), np.arange(nb)[good], prof[good])
    # periodic smoothing (width 3 bins) to remove median noise
    sm = (np.roll(prof, 1) + 2 * prof + np.roll(prof, -1)) / 4
    return sm


def events(data, P, T0):
    ev = []
    for sec in SECTORS:
        t = data[sec][0]
        n0 = int(np.floor((t.min() - T0) / (P / 2)))
        n1 = int(np.ceil((t.max() - T0) / (P / 2)))
        for n in range(n0, n1 + 1):
            tc = T0 + n * P / 2
            kind = "p" if n % 2 == 0 else "s"
            m = np.abs(t - tc) < 0.16
            if m.sum() < 5:
                continue
            ev.append(dict(sec=sec, n=n, tc=tc, kind=kind, npts=int(m.sum())))
    return pd.DataFrame(ev)


def measure_shift(t, y, sig, tc, P, tmpl, nb=800):
    """Fit y = b + a*template(phase shifted by dt) in a window around tc."""
    nbins = nb
    # grid dt in days; fast linear fit per dt
    dts = np.arange(-0.006, 0.006001, 0.00003)
    chi = np.empty_like(dts)
    tmpl_f = tmpl
    for i, dt in enumerate(dts):
        ph = ((t - (tc + dt)) / P) % 1.0
        v = tmpl_f[np.minimum((ph * nbins).astype(int), nbins - 1)]
        # linear y = b + a*v
        A = np.column_stack([np.ones_like(v), v])
        w = 1.0 / sig**2
        co = np.linalg.lstsq(A * w, y * w, rcond=None)[0]
        r = y - A @ co
        chi[i] = np.sum(r**2) / sig**2
    i0 = int(np.argmin(chi))
    # parabolic refinement
    if 0 < i0 < len(dts) - 1:
        y0, y1, y2 = chi[i0 - 1], chi[i0], chi[i0 + 1]
        den = y0 - 2 * y1 + y2
        off = 0.5 * (y0 - y2) / den if den > 0 else 0.0
        dt = dts[i0] + off * (dts[1] - dts[0])
        dp = 1.0 / den if den > 0 else np.nan
        err = np.sqrt(dp) * (dts[1] - dts[0]) if np.isfinite(dp) else np.nan
    else:
        dt, err = dts[i0], np.nan
    return dt, err, chi[i0], len(t)


def run(ap="f2", mask="02048", nb=800):
    data = {sec: get_sector(sec, ap, mask) for sec in SECTORS}
    P, T0 = P_INI, T0_INI
    for it in range(3):
        tmpl = make_template(data, P, T0, nb=nb)
        ev = events(data, P, T0)
        for i, row in ev.iterrows():
            sec, tc = row.sec, row.tc
            t, y, sig = data[sec]
            m = np.abs(t - tc) < 0.16
            dt, err, chired, nn = measure_shift(t[m], y[m], sig, tc, P, tmpl, nb=nb)
            ev.loc[i, "dt"] = dt
            ev.loc[i, "dt_err"] = err
            ev.loc[i, "chi2"] = chired
            ev.loc[i, "used"] = nn
            ev.loc[i, "tobs"] = tc + dt
        ev.to_csv(TEAM / f"dm_sge_timing_iter{it}_{ap}_{mask}.csv", index=False)
        isp = ev.kind == "p"
        # joint linear fit with separate intercept for p/s
        A = np.column_stack([(ev.n.to_numpy() / 2.0), isp.to_numpy().astype(float)])
        good = np.isfinite(ev.tobs.to_numpy()) & np.isfinite(ev.dt_err.to_numpy()) & (ev.dt_err.to_numpy() < 0.004) & (ev.dt_err.to_numpy() > 0)
        # robust: reject |dt|>0.004 (should already be small)
        good &= np.abs(ev.dt.to_numpy()) < 0.004
        w = 1.0 / ev.dt_err.to_numpy()[good]**2
        co = np.linalg.lstsq((A[good] * w[:, None]), ev.tobs.to_numpy()[good] * w, rcond=None)[0]
        Pnew, Tsep = co[0], co[1]
        # T0 convention: primary at n even: time = n/2*P + Tsep
        T0new = Tsep
        print(f"iter {it} {ap} mask{mask}: P={Pnew:.8f} Tsep={Tsep:.6f} "
              f"n_used={good.sum()}/{len(ev)}")
        P, T0 = Pnew, T0new
    # final residuals with per-kind intercept
    ev["oc"] = ev.tobs - (ev.n / 2.0 * P + np.where(ev.kind == "p", T0, Tsep))
    ev["oc_sec"] = ev.oc * 86400
    for kind in ["p", "s"]:
        z = ev[(ev.kind == kind) & np.isfinite(ev.oc)]
        print(f"  {kind}: n={len(z)} rms={z.oc.std()*86400:.1f}s median_err={np.nanmedian(z.dt_err)*86400:.1f}s")
    ev.to_csv(TEAM / f"dm_sge_timing_final_{ap}_{mask}.csv", index=False)
    return ev, P, T0


if __name__ == "__main__":
    for ap in ["f2", "f1"]:
        for mask in ["02048", "0"]:
            ev, P, T0 = run(ap, mask)
            print("final", ap, mask, "P", P, "T0", T0, flush=True)
