"""Template-free eclipse timing by dip bisectors (Kwee-van Woerden fallback).

Each eclipse is timed on its own. No empirical or parametric eclipse template
is fitted. The reported time is the median of ingress/egress midpoints at
several depths through the dip.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from astropy.io import fits
from scipy.stats import binned_statistic

DAY = 86400.0
BISECTOR_LEVELS = (0.30, 0.45, 0.60, 0.75)


@dataclass
class LightCurve:
    time: np.ndarray
    flux: np.ndarray
    flux_err: np.ndarray
    sector: np.ndarray


@dataclass
class EclipseTime:
    tic: int
    kind: str  # 'p' or 's'
    sector: int
    cycle: int
    time_btjd: float
    err_days: float
    n_levels: int
    depth: float
    method: str


def load_star(cache_dir: Path, tic: int) -> LightCurve:
    folder = cache_dir / f"tic_{tic}"
    files = sorted(folder.glob("s*_lc.fits"))
    if not files:
        raise FileNotFoundError(f"no cached 120 s light curves for TIC {tic}")
    times, fluxes, errs, sectors = [], [], [], []
    for path in files:
        with fits.open(path, memmap=False) as hdul:
            sector = int(hdul[0].header["SECTOR"])
            data = hdul[1].data
            t = np.asarray(data["TIME"], dtype=float)
            f = np.asarray(data["PDCSAP_FLUX"], dtype=float)
            e = np.asarray(data["PDCSAP_FLUX_ERR"], dtype=float)
            q = np.asarray(data["QUALITY"], dtype=int)
        good = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (q == 0)
        if not np.any(good):
            continue
        med = np.nanmedian(f[good])
        if not np.isfinite(med) or med == 0:
            continue
        times.append(t[good])
        fluxes.append(f[good] / med)
        errs.append(e[good] / med)
        sectors.append(np.full(good.sum(), sector, dtype=int))
    if not times:
        raise RuntimeError("all cadences removed by QUALITY==0 / finite cuts")
    time = np.concatenate(times)
    flux = np.concatenate(fluxes)
    flux_err = np.concatenate(errs)
    sector = np.concatenate(sectors)
    order = np.argsort(time)
    time, flux, flux_err, sector = time[order], flux[order], flux_err[order], sector[order]
    return LightCurve(time, flux, flux_err, sector)


def _phase(time, t0, period):
    return ((time - t0) / period) % 1.0


def _fold_median(time, flux, t0, period, nbin=400):
    phase = _phase(time, t0, period)
    med, edges, _ = binned_statistic(phase, flux, statistic="median", bins=nbin, range=(0.0, 1.0))
    centers = 0.5 * (edges[:-1] + edges[1:])
    return centers, med


def refine_period(lc: LightCurve, t0: float, period: float):
    """Pick the period that maximises the deepest folded dip.

    Catalogue periods are good, but a small error smears eclipses over a
    multi-year TESS baseline and can hide an otherwise obvious primary.
    """
    span = float(lc.time.max() - lc.time.min())
    # allow enough drift to cover ~half an eclipse over the baseline, with a floor
    frac = max(0.0015, min(0.004, 0.4 * period / max(span, period)))
    coarse = period * (1.0 + np.linspace(-frac, frac, 81))
    # subsample for the period scan; the fold depth is unchanged at this cadence
    step = 3 if len(lc.time) > 40000 else 1
    t_scan = lc.time[::step]
    f_scan = lc.flux[::step]

    def fold_depth(p):
        _, med = _fold_median(t_scan, f_scan, t0, p, nbin=120)
        if not np.isfinite(med).any():
            return -np.inf
        return float(np.nanmedian(med) - np.nanmin(med))

    depths = np.array([fold_depth(p) for p in coarse])
    p_best = float(coarse[int(np.nanargmax(depths))])
    pstep = coarse[1] - coarse[0]
    fine = np.linspace(p_best - pstep, p_best + pstep, 31)
    depths_f = np.array([fold_depth(p) for p in fine])
    return float(fine[int(np.nanargmax(depths_f))])


def refine_primary_epoch(lc: LightCurve, t0: float, period: float):
    """Scan a small epoch shift so the deepest folded dip sits at phase 0."""

    def depth_at(dt):
        phase = _phase(lc.time, t0 + dt, period)
        near = np.minimum(phase, 1.0 - phase) < 0.025
        far = (phase > 0.15) & (phase < 0.85)
        if near.sum() < 8 or far.sum() < 20:
            return -np.inf
        return float(np.median(lc.flux[far]) - np.median(lc.flux[near]))

    coarse = np.linspace(-0.08, 0.08, 81)
    depths = np.array([depth_at(dt) for dt in coarse])
    if not np.isfinite(depths).any():
        return t0, period
    dt0 = float(coarse[int(np.nanargmax(depths))])
    fine = np.linspace(dt0 - 0.004, dt0 + 0.004, 41)
    depths_f = np.array([depth_at(dt) for dt in fine])
    dt = float(fine[int(np.nanargmax(depths_f))])
    return t0 + dt, period


def measure_eclipse_shape(lc: LightCurve, t0: float, period: float, phase0: float):
    """Return duration (days), depth, and out-of-eclipse scatter from the fold."""
    phase = _phase(lc.time, t0, period)
    dphi = np.abs(((phase - phase0 + 0.5) % 1.0) - 0.5)
    wing = (dphi > 0.10) & (dphi < 0.22)
    if wing.sum() < 20:
        wing = dphi > 0.10
    if wing.sum() < 10:
        return None
    cont = np.median(lc.flux[wing])
    scatter = 1.4826 * np.median(np.abs(lc.flux[wing] - cont))
    # depth from the folded median, so a narrow eclipse is not diluted by a wide core
    centers, med = _fold_median(lc.time, lc.flux, t0, period, nbin=500)
    d = np.abs(((centers - phase0 + 0.5) % 1.0) - 0.5)
    near = (d < 0.03) & np.isfinite(med)
    if near.sum() < 2:
        return None
    depth = float(cont - np.nanmin(med[near]))
    if depth <= 0:
        return None
    # duration: phase span where the folded median is below 20% of the dip
    in_win = d < 0.20
    thresh = cont - 0.20 * depth
    below = in_win & np.isfinite(med) & (med < thresh)
    if below.sum() < 2:
        duration = 0.04 * period
    else:
        duration = (d[below].max() * 2.0) * period
    duration = float(np.clip(duration, 0.015 * period, 0.18 * period))
    return {"duration": duration, "depth": float(depth), "scatter": float(max(scatter, 1e-6)), "cont": float(cont)}


def find_secondary_phase(lc: LightCurve, t0: float, period: float, primary_duration: float):
    """Find the secondary as a local minimum on the folded median curve."""
    centers, med = _fold_median(lc.time, lc.flux, t0, period, nbin=400)
    nbin = len(centers)
    # light smoothing so one noisy bin does not become a fake eclipse
    smooth = med.copy()
    for i in range(nbin):
        vals = [med[(i + k) % nbin] for k in (-1, 0, 1)]
        vals = [v for v in vals if np.isfinite(v)]
        smooth[i] = np.median(vals) if vals else np.nan
    dphi = np.minimum(centers, 1.0 - centers)
    mask_p = dphi < max(0.06, 1.15 * primary_duration / period)
    usable = (~mask_p) & np.isfinite(smooth)
    if usable.sum() < 20:
        return None
    # high-pass scatter: ellipsoidal variation must not hide a real secondary
    sm = smooth[usable]
    if sm.size >= 3:
        scatter = 1.4826 * np.nanmedian(np.abs(np.diff(sm))) / np.sqrt(2.0)
    else:
        scatter = 1.4826 * np.nanmedian(np.abs(sm - np.nanmedian(sm)))
    scatter = max(float(scatter), 1e-5)

    best = None
    for i in range(nbin):
        if not usable[i]:
            continue
        left, right = smooth[(i - 1) % nbin], smooth[(i + 1) % nbin]
        if not (np.isfinite(left) and np.isfinite(right)):
            continue
        if not (smooth[i] <= left and smooth[i] <= right):
            continue
        # local continuum from bins ~0.08-0.14 away in phase
        shoulders = []
        for k in range(1, nbin // 2):
            dp = min(abs(centers[(i + k) % nbin] - centers[i]), 1.0 - abs(centers[(i + k) % nbin] - centers[i]))
            if 0.08 <= dp <= 0.14 and np.isfinite(smooth[(i + k) % nbin]):
                shoulders.append(smooth[(i + k) % nbin])
            dp2 = min(abs(centers[(i - k) % nbin] - centers[i]), 1.0 - abs(centers[(i - k) % nbin] - centers[i]))
            if 0.08 <= dp2 <= 0.14 and np.isfinite(smooth[(i - k) % nbin]):
                shoulders.append(smooth[(i - k) % nbin])
        if len(shoulders) < 4:
            continue
        cont = float(np.median(shoulders))
        depth = cont - float(smooth[i])
        if best is None or depth > best[0]:
            best = (depth, float(centers[i]), cont)

    if best is not None and best[0] >= max(2.8 * scatter, 0.00035):
        return best[1], best[0]

    # fallback: evaluate phase 0.5 against its local shoulders
    i05 = int(np.argmin(np.abs(centers - 0.5)))
    shoulders = []
    for i, c in enumerate(centers):
        dp = min(abs(c - 0.5), 1.0 - abs(c - 0.5))
        if 0.08 <= dp <= 0.14 and np.isfinite(smooth[i]):
            shoulders.append(smooth[i])
    if shoulders and np.isfinite(smooth[i05]):
        depth05 = float(np.median(shoulders) - smooth[i05])
        if depth05 >= max(2.4 * scatter, 0.0003):
            return 0.5, depth05
    return None


def _interp_crossing(t, f, i_left, i_right, level):
    f1, f2 = f[i_left], f[i_right]
    if f2 == f1:
        return 0.5 * (t[i_left] + t[i_right])
    frac = (level - f1) / (f2 - f1)
    frac = min(1.0, max(0.0, frac))
    return t[i_left] + frac * (t[i_right] - t[i_left])


def _walk_crossing(t, f, i_min, level, direction):
    """Walk from the minimum outward until flux rises through `level`."""
    n = len(t)
    i = i_min
    step = -1 if direction < 0 else 1
    while 0 <= i + step < n and f[i] < level:
        i_next = i + step
        if f[i_next] >= level:
            if direction < 0:
                return _interp_crossing(t, f, i_next, i, level), i
            return _interp_crossing(t, f, i, i_next, level), i
        i = i_next
    return None


def _crossing_error(t, f, i_cross, scatter):
    """Timing error from a local linear slope around a crossing index."""
    n = len(t)
    i0 = max(0, i_cross - 3)
    i1 = min(n, i_cross + 4)
    if i1 - i0 < 3:
        dt = np.median(np.diff(t)) if n > 1 else 120.0 / DAY
        return dt
    tt, ff = t[i0:i1], f[i0:i1]
    try:
        slope, intercept = np.polyfit(tt, ff, 1)
    except np.linalg.LinAlgError:
        slope = 0.0
        intercept = 0.0
    if abs(slope) < 1e-8:
        dt = np.median(np.diff(t))
        return dt
    resid = ff - (slope * tt + intercept)
    local = 1.4826 * np.median(np.abs(resid - np.median(resid)))
    sig = max(scatter, local, 1e-6)
    return float(sig / (abs(slope) * np.sqrt(i1 - i0)))


def bisector_time(t, f, e, duration):
    """Median of dip bisectors. Returns (time, err_days, n_levels, depth) or None."""
    if len(t) < 10:
        return None
    i_min = int(np.argmin(f))
    # reject if the minimum sits on the window edge
    if i_min < 2 or i_min > len(t) - 3:
        return None
    # local continuum from the outer thirds of the window
    n = len(t)
    outer = np.zeros(n, dtype=bool)
    outer[: max(3, n // 5)] = True
    outer[-max(3, n // 5) :] = True
    if outer.sum() < 4:
        return None
    # linear continuum
    try:
        coef = np.polyfit(t[outer], f[outer], 1)
        cont = np.polyval(coef, t)
    except np.linalg.LinAlgError:
        cont = np.full_like(f, np.median(f[outer]))
    fn = f / cont
    en = e / np.median(cont)
    depth = 1.0 - fn[i_min]
    scatter = 1.4826 * np.median(np.abs(fn[outer] - np.median(fn[outer])))
    scatter = max(scatter, 1e-6)
    if depth < 3.5 * scatter:
        return None
    # re-find minimum on normalised flux
    i_min = int(np.argmin(fn))
    if i_min < 2 or i_min > len(t) - 3:
        return None
    mids = []
    phot_errs = []
    for lev in BISECTOR_LEVELS:
        level = 1.0 - lev * depth
        hit_in = _walk_crossing(t, fn, i_min, level, -1)
        hit_eg = _walk_crossing(t, fn, i_min, level, +1)
        if hit_in is None or hit_eg is None:
            continue
        t_in, i_in = hit_in
        t_eg, i_eg = hit_eg
        if not (t_eg > t_in):
            continue
        width = t_eg - t_in
        if width < 0.15 * duration or width > 1.8 * duration:
            continue
        mids.append(0.5 * (t_in + t_eg))
        sig_in = _crossing_error(t, fn, i_in, scatter)
        sig_eg = _crossing_error(t, fn, i_eg, scatter)
        phot_errs.append(0.5 * np.hypot(sig_in, sig_eg))
    if len(mids) < 2:
        return None
    mids = np.asarray(mids)
    t_ecl = float(np.median(mids))
    mad = 1.4826 * np.median(np.abs(mids - t_ecl))
    err_scatter = max(mad, 1e-6) / np.sqrt(len(mids))
    # bisector levels share the same cadences, so do not divide by sqrt(n_levels)
    err_phot = float(np.median(phot_errs)) if phot_errs else err_scatter
    err = float(np.hypot(err_scatter, err_phot))
    # cadence floor: we cannot honestly claim better than ~2 s on 120 s data
    err = max(err, 2.0 / DAY)
    # reject wildly inconsistent bisectors (asymmetric junk / spots)
    if mad * DAY > max(180.0, 0.25 * duration * DAY):
        return None
    return t_ecl, err, len(mids), float(depth)


def kwee_van_woerden(t, f, t_guess, duration):
    """Symmetry minimisation around trial centres. Template-free fallback."""
    if len(t) < 12:
        return None
    half = 0.55 * duration
    grid = np.linspace(t_guess - 0.25 * duration, t_guess + 0.25 * duration, 81)
    # interpolate onto a regular grid for pairing
    order = np.argsort(t)
    t, f = t[order], f[order]
    scores = []
    for tm in grid:
        dts = np.linspace(0.08 * duration, half, 18)
        acc = 0.0
        n = 0
        for dt in dts:
            fl = np.interp(tm - dt, t, f, left=np.nan, right=np.nan)
            fr = np.interp(tm + dt, t, f, left=np.nan, right=np.nan)
            if np.isfinite(fl) and np.isfinite(fr):
                acc += (fl - fr) ** 2
                n += 1
        scores.append(acc / n if n >= 8 else np.inf)
    scores = np.asarray(scores)
    if not np.isfinite(scores).any():
        return None
    i = int(np.argmin(scores))
    if i == 0 or i == len(grid) - 1:
        return None
    # parabolic refinement
    y0, y1, y2 = scores[i - 1], scores[i], scores[i + 1]
    if not np.isfinite([y0, y1, y2]).all():
        return None
    denom = y0 - 2 * y1 + y2
    shift = 0.0 if (not np.isfinite(denom) or denom == 0) else 0.5 * (y0 - y2) / denom
    t_ecl = float(grid[i] + shift * (grid[1] - grid[0]))
    if not np.isfinite(t_ecl):
        return None
    # curvature -> error
    curv = max(denom, 1e-12) if np.isfinite(denom) else 1e-12
    err = float((grid[1] - grid[0]) * np.sqrt(max(y1, 1e-12) / curv))
    if not np.isfinite(err):
        err = 30.0 / DAY
    err = max(err, 4.0 / DAY)
    return t_ecl, err


def time_one_eclipse(lc: LightCurve, t_pred: float, duration: float, period: float):
    # Full window = eclipse duration plus out-of-eclipse baseline on both sides.
    half = 0.50 * duration + max(0.30 * duration, 0.025)
    half = min(half, 0.22 * period)
    half = max(half, 0.55 * duration, 0.020)
    sel = np.abs(lc.time - t_pred) <= half
    if sel.sum() < 10:
        return None
    t, f, e = lc.time[sel], lc.flux[sel], lc.flux_err[sel]
    # need coverage on both sides of the predicted centre
    if np.sum(t < t_pred) < 4 or np.sum(t > t_pred) < 4:
        return None
    sector = int(np.median(lc.sector[sel]))
    bis = bisector_time(t, f, e, duration)
    if bis is not None:
        t_ecl, err, nlev, depth = bis
        if (not np.isfinite(t_ecl)) or (not np.isfinite(err)) or err <= 0:
            bis = None
        elif abs(t_ecl - t_pred) > 0.45 * duration:
            return None
        else:
            return t_ecl, err, sector, nlev, depth, "bisector"
    kvw = kwee_van_woerden(t, f, t_pred, duration)
    if kvw is None:
        return None
    t_ecl, err = kvw
    if (not np.isfinite(t_ecl)) or (not np.isfinite(err)) or err <= 0:
        return None
    if abs(t_ecl - t_pred) > 0.45 * duration:
        return None
    depth = float(np.median(f[: max(3, len(f) // 5)]) - np.min(f))
    return t_ecl, err, sector, 0, depth, "kvw"


def _cycle_of(t, t0, period):
    return int(np.round((t - t0) / period))


def _fold_depth(lc: LightCurve, t0: float, period: float) -> float:
    _, med = _fold_median(lc.time, lc.flux, t0, period, nbin=160)
    if not np.isfinite(med).any():
        return -np.inf
    return float(np.nanmedian(med) - np.nanmin(med))


def time_star(tic: int, lc: LightCurve, t0: float, period: float):
    period_ref = refine_period(lc, t0, period)
    # keep the catalogue period if the scan wandered onto a weaker fold
    if _fold_depth(lc, t0, period) > _fold_depth(lc, t0, period_ref):
        period_ref = period
    period = period_ref
    t0, period = refine_primary_epoch(lc, t0, period)
    # if the catalogue epoch still misses the deepest dip, lock onto that dip
    centers, med = _fold_median(lc.time, lc.flux, t0, period, nbin=360)
    if np.isfinite(med).any():
        phase_min = float(centers[int(np.nanargmin(med))])
        if phase_min > 0.5:
            phase_min -= 1.0
        if abs(phase_min) > 0.03:
            t0 = t0 + phase_min * period
            t0, period = refine_primary_epoch(lc, t0, period)
    shape_p = measure_eclipse_shape(lc, t0, period, 0.0)
    fold_depth = _fold_depth(lc, t0, period)
    # a shallow but coherent fold can still yield usable bisector times
    weak_ok = shape_p is not None and fold_depth >= 0.002
    if shape_p is None or (shape_p["depth"] < 2.5 * shape_p["scatter"] and not weak_ok):
        raise RuntimeError(
            f"no primary eclipse detected in folded light curve (fold depth {fold_depth:.5f})"
        )

    primaries = []
    e_min = _cycle_of(lc.time.min(), t0, period) - 1
    e_max = _cycle_of(lc.time.max(), t0, period) + 1
    for cycle in range(e_min, e_max + 1):
        t_pred = t0 + cycle * period
        got = time_one_eclipse(lc, t_pred, shape_p["duration"], period)
        if got is None:
            continue
        t_ecl, err, sector, nlev, depth, method = got
        primaries.append(
            EclipseTime(tic, "p", sector, cycle, t_ecl, err, nlev, depth, method)
        )
    if len(primaries) < 3:
        raise RuntimeError(f"only {len(primaries)} primary eclipses timed")

    # linear primary ephemeris, then re-time once
    E = np.array([p.cycle for p in primaries], dtype=float)
    T = np.array([p.time_btjd for p in primaries], dtype=float)
    W = 1.0 / np.array([p.err_days for p in primaries]) ** 2
    A = np.column_stack([np.ones_like(E), E])
    Aw = A * np.sqrt(W)[:, None]
    Tw = T * np.sqrt(W)
    coef, *_ = np.linalg.lstsq(Aw, Tw, rcond=None)
    t0_fit, period_fit = float(coef[0]), float(coef[1])
    if not (0.7 < period_fit < 12.0):
        t0_fit, period_fit = t0, period

    shape_p = measure_eclipse_shape(lc, t0_fit, period_fit, 0.0) or shape_p
    primaries = []
    e_min = _cycle_of(lc.time.min(), t0_fit, period_fit) - 1
    e_max = _cycle_of(lc.time.max(), t0_fit, period_fit) + 1
    for cycle in range(e_min, e_max + 1):
        t_pred = t0_fit + cycle * period_fit
        got = time_one_eclipse(lc, t_pred, shape_p["duration"], period_fit)
        if got is None:
            continue
        t_ecl, err, sector, nlev, depth, method = got
        cycle_obs = _cycle_of(t_ecl, t0_fit, period_fit)
        primaries.append(
            EclipseTime(tic, "p", sector, cycle_obs, t_ecl, err, nlev, depth, method)
        )

    secondaries = []
    sec = find_secondary_phase(lc, t0_fit, period_fit, shape_p["duration"])
    phase_s = None
    if sec is not None:
        phase_s, _ = sec
        t0_s = t0_fit + phase_s * period_fit
        shape_s = measure_eclipse_shape(lc, t0_fit, period_fit, phase_s)
        duration_s = shape_s["duration"] if shape_s else shape_p["duration"]
        e_min = _cycle_of(lc.time.min(), t0_s, period_fit) - 1
        e_max = _cycle_of(lc.time.max(), t0_s, period_fit) + 1
        for cycle in range(e_min, e_max + 1):
            t_pred = t0_s + cycle * period_fit
            got = time_one_eclipse(lc, t_pred, duration_s, period_fit)
            if got is None:
                continue
            t_ecl, err, sector, nlev, depth, method = got
            cycle_obs = _cycle_of(t_ecl, t0_s, period_fit)
            secondaries.append(
                EclipseTime(tic, "s", sector, cycle_obs, t_ecl, err, nlev, depth, method)
            )

    meta = {
        "t0_refined": t0_fit,
        "period_refined": period_fit,
        "phase_secondary": phase_s,
        "n_primary": len(primaries),
        "n_secondary": len(secondaries),
        "primary_depth": shape_p["depth"],
        "primary_duration": shape_p["duration"],
    }
    return primaries + secondaries, meta
