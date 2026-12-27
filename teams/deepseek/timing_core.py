"""Sector-folded timing engine for team deepseek.

The eclipse times are NOT measured eclipse by eclipse.  For every sector the
light curve is folded at the trial period and one phase shift is fitted to the
folded curve against a common folded template.  The shift is converted to a
sector-averaged time with n_eclipses equal to the number of eclipse cycles
contributing data to that folded curve.

Steps for each star
-------------------
1. Read the 120-s SPOC PDCSAP light curve, keep QUALITY == 0 finite points.
2. Remove slow time trends per contiguous sector segment with a cubic fitted
   only to out-of-eclipse points.
3. Phase-bin each sector (bin median) and subtract a low-order Fourier
   baseline fitted outside the primary and secondary windows.
4. Locate a consistent primary phase from the folded data; locate a secondary
   phase if a significant second dip is present.
5. Iteratively build a common folded template and fit one phase shift per
   sector to it.  Errors come from the Fisher/curvature of the profiled
   chi-square, inflated by sqrt(reduced chi-square) when that exceeds one.

Only measurements returned by this module enter the final tables.  Failed
fits are recorded with a reason and never filled in.
"""

from __future__ import annotations

import math
import pathlib
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize_scalar
from scipy.signal import find_peaks


def wrap(x):
    """Wrap phase into [-0.5, 0.5)."""
    return (np.asarray(x, dtype=float) + 0.5) % 1.0 - 0.5


def half_window(morph: float) -> float:
    """Half-width in orbital phase of each eclipse fitting window."""
    return float(max(0.03, min(0.20, 0.28 * float(morph))))


def search_radius(half: float) -> float:
    """Maximum phase shift fitted around the folded template centre."""
    return float(min(0.04, 0.25 * half))


def n_phase_bins(half: float) -> int:
    """Number of phase bins around the full orbit."""
    return int(np.clip(round(90.0 / half), 600, 2400))


def load_sector(path, flux_column: str = "PDCSAP_FLUX",
                err_column: str = "PDCSAP_FLUX_ERR") -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return time, normalised flux (median 0) and flux errors.

    Round 2 uses the same function with SAP_FLUX/SAP_FLUX_ERR.
    """
    data = fits.getdata(path, 1)
    good = (
        (data["QUALITY"] == 0)
        & np.isfinite(data["TIME"])
        & np.isfinite(data[flux_column])
        & np.isfinite(data[err_column])
        & (data[flux_column] > 0)
        & (data[err_column] > 0)
    )
    t = np.asarray(data["TIME"][good], dtype=float)
    f = np.asarray(data[flux_column][good], dtype=float)
    e = np.asarray(data[err_column][good], dtype=float)
    med = float(np.median(f))
    return t, f / med - 1.0, e / med


def full_phase_profile(t, y, t0, P, nb):
    """Median flux per phase bin over the whole orbit (no detrending)."""
    edges = np.linspace(-0.5, 0.5, nb + 1)
    phase = wrap((t - t0) / P)
    idx = np.clip(np.searchsorted(edges, phase, side="right") - 1, 0, nb - 1)
    order = np.argsort(idx, kind="stable")
    sidx = idx[order]
    sy = y[order]
    starts = np.r_[0, np.flatnonzero(np.diff(sidx)) + 1]
    ends = np.r_[starts[1:], len(sidx)]
    med = np.full(nb, np.nan)
    counts = np.zeros(nb, dtype=int)
    for a, b in zip(starts, ends):
        k = int(sidx[a])
        med[k] = float(np.median(sy[a:b]))
        counts[k] = b - a
    return (edges[:-1] + edges[1:]) / 2.0, med, counts


def detect_dips(t, y, t0, P, half, nphase):
    """Find primary and candidate secondary phases in a raw folded profile.

    The primary is selected from significant minima as the one nearest phase
    zero (the catalogue epoch), unless only one strong dip exists (then that
    dips is used; this handles large secular phase offsets).  A secondary is
    the most prominent remaining minimum sufficiently far from the primary.
    """
    nb = nphase
    ph, med, counts = full_phase_profile(t, y, t0, P, nb)
    ok = np.isfinite(med) & (counts > 0)
    if ok.sum() < max(30, nb // 4):
        return None
    ii = np.arange(nb)
    filled = np.interp(ii, ii[ok], med[ok], period=nb)
    sm = gaussian_filter1d(filled, 1.5, mode="wrap")
    peaks, props = find_peaks(
        -sm, distance=max(3, int(round(0.012 * nb))), prominence=0.0
    )
    if len(peaks) == 0:
        return None
    prom = np.asarray(props["prominences"], dtype=float)
    imax = int(np.argmax(prom))
    maxprom = float(prom[imax])
    # roughness of the smoothed profile: used only to reject flat/noise-only
    # light curves, never to set a timing error.
    sigma_r = float(1.4826 * np.median(np.abs(np.diff(sm))) / np.sqrt(2.0))
    if not np.isfinite(sigma_r) or sigma_r <= 0:
        sigma_r = 0.0
    phases = ph[peaks]
    dist0 = np.abs(wrap(phases))
    strong = prom >= 0.15 * maxprom
    if strong.any():
        primary_idx = int(np.where(strong)[0][np.argmin(dist0[strong])])
    else:
        primary_idx = imax
    p_phase = float(phases[primary_idx])
    p_prom = float(prom[primary_idx])

    min_sep = max(0.08, 0.95 * half)
    other = np.array(
        [i for i in range(len(peaks)) if i != primary_idx
         and abs(float(wrap(phases[i] - p_phase))) > min_sep],
        dtype=int,
    )
    s_phase = None
    s_prom = 0.0
    sec_detected = False
    if len(other):
        j = int(other[np.argmax(prom[other])])
        s_phase = float(phases[j])
        s_prom = float(prom[j])
        # A secondary must be a prominent dip, not a roughness wiggle.
        sec_detected = bool(
            s_prom >= max(6.0 * sigma_r, 0.04 * maxprom)
            and s_prom > 0
        )
    return dict(
        p_phase=p_phase,
        p_prom=p_prom,
        s_phase=s_phase if sec_detected else None,
        s_prom=s_prom if sec_detected else 0.0,
        maxprom=maxprom,
        sigma_r=sigma_r,
        primary_snr=maxprom / sigma_r if sigma_r > 0 else float("inf"),
        secondary_snr=s_prom / sigma_r if sigma_r > 0 else float("inf"),
        sec_detected=sec_detected,
        n_dips=int(len(peaks)),
    )


def time_detrend(t, y, e, t0, P, centers, half, degree=3, gap=0.5):
    """Remove slow time trends using only out-of-eclipse parts of each orbit."""
    phase = wrap((t - t0) / P)
    outside = np.ones(len(t), dtype=bool)
    for c in centers:
        outside &= np.abs(wrap(phase - c)) > 0.9 * half
    cuts = np.flatnonzero(np.diff(t) > gap) + 1
    bounds = np.r_[0, cuts, len(t)]
    model = np.zeros(len(t))
    used_segments = 0
    for a, b in zip(bounds[:-1], bounds[1:]):
        tt, yy, ee = t[a:b], y[a:b], e[a:b]
        oo = outside[a:b]
        if oo.sum() < degree + 5 or np.ptp(tt[oo]) < 0.5:
            # Cannot fit this segment independently: remove only its
            # out-of-eclipse median level (constant, no polynomial).
            level = float(np.median(yy[oo])) if oo.any() else float(np.median(yy))
            model[a:b] = level
            continue
        x = (tt - np.mean(tt[oo])) / max(float(np.ptp(tt[oo])), 1e-6)
        ww = 1.0 / np.maximum(ee[oo], 1e-5) ** 2
        keep = np.ones(oo.sum(), dtype=bool)
        xo = x[oo]
        yo = yy[oo]
        pred = np.zeros_like(tt)
        for _ in range(4):
            X = np.vander(xo[keep], degree + 1)
            w = ww[keep]
            try:
                beta = np.linalg.lstsq(
                    X * np.sqrt(w)[:, None], yo[keep] * np.sqrt(w), rcond=None
                )[0]
            except np.linalg.LinAlgError:
                beta = None
                break
            pred = np.vander(x, degree + 1) @ beta
            resid = yo - pred[oo]
            sig = 1.4826 * np.median(np.abs(resid - np.median(resid)))
            if not np.isfinite(sig) or sig <= 0:
                break
            new_keep = np.abs(resid - np.median(resid)) <= 4.0 * sig
            if new_keep.sum() < degree + 5 or np.array_equal(new_keep, keep):
                break
            keep = new_keep
        if beta is None:
            level = float(np.median(yy[oo]))
            model[a:b] = level
        else:
            model[a:b] = pred
            used_segments += 1
    return y - model, outside


def phase_bins(t, y, e, t0, P, nphase):
    """Robust mean flux and phase in each bin around the full orbit."""
    phase = wrap((t - t0) / P)
    edges = np.linspace(-0.5, 0.5, nphase + 1)
    idx = np.clip(np.searchsorted(edges, phase, side="right") - 1, 0, nphase - 1)
    order = np.argsort(idx, kind="stable")
    sidx = idx[order]
    sy = y[order]
    se = e[order]
    sp = phase[order]
    starts = np.r_[0, np.flatnonzero(np.diff(sidx)) + 1]
    ends = np.r_[starts[1:], len(sidx)]
    rows = []
    for a, b in zip(starts, ends):
        n = b - a
        if n < 4:
            continue
        yy = sy[a:b]
        med = float(np.median(yy))
        mad = 1.4826 * float(np.median(np.abs(yy - med)))
        if not np.isfinite(mad) or mad <= 0:
            continue
        keep = np.abs(yy - med) <= max(5.0 * mad, 1e-8)
        if keep.sum() < 3:
            continue
        yy = yy[keep]
        ee = se[a:b][keep]
        scatter = float(np.std(yy, ddof=1))
        formal = float(np.median(ee))
        scatter = max(scatter, formal, 1e-7)
        rows.append(
            (float(np.mean(sp[a:b][keep])), float(np.mean(yy)),
             len(yy) / scatter**2, float(len(yy)))
        )
    if not rows:
        return np.empty((0, 4))
    return np.asarray(rows, dtype=float)


def subtract_fourier(profile, centers, half, order=3):
    """Subtract a smooth per-sector baseline outside both eclipse windows."""
    ph, y, w, n = profile.T
    out = np.ones(len(ph), dtype=bool)
    for c in centers:
        out &= np.abs(wrap(ph - c)) > half
    if out.sum() < 2 * order + 4:
        raise ValueError(f"only {int(out.sum())} baseline bins")
    cols = [np.ones(len(ph))]
    for k in range(1, order + 1):
        cols.append(np.cos(2 * np.pi * k * ph))
        cols.append(np.sin(2 * np.pi * k * ph))
    X = np.column_stack(cols)
    sw = np.sqrt(w[out])
    beta = np.linalg.lstsq(X[out] * sw[:, None], y[out] * sw, rcond=None)[0]
    base = X @ beta
    rms = float(np.sqrt(np.average((y[out] - base[out]) ** 2, weights=w[out])))
    return ph, y - base, w, base, rms


def circular_mean_phase(values):
    """Vector mean angle, returned on the same [-0.5,0.5] phase scale."""
    v = np.asarray(values, float)
    if len(v) == 0:
        return None
    s = float(np.mean(np.sin(2 * np.pi * v)))
    c = float(np.mean(np.cos(2 * np.pi * v)))
    return float(np.arctan2(s, c) / (2 * np.pi))


def circular_median_phase(values):
    """Robust circular location: candidate near the circular mean, absolute
    wrapped-distance median."""
    v = np.asarray(values, float)
    if len(v) == 0:
        return None
    start = circular_mean_phase(v)
    grid = wrap(start + np.linspace(-0.25, 0.25, 1001))
    cost = np.array([np.sum(np.abs(wrap(v - q))) for q in grid])
    return float(grid[int(np.argmin(cost))])


def build_template(aligned, half, R, nplot=401):
    """Median aligned residual folded curve around phase zero."""
    grid = np.linspace(-(half + R), half + R, nplot)
    vals = []
    for u, y, w in aligned:
        order = np.argsort(u)
        uu = u[order]
        yy = y[order]
        # np.interp needs increasing x; strip duplicate/non-finite values
        good = np.isfinite(uu) & np.isfinite(yy)
        uu, yy = uu[good], yy[good]
        if len(uu) < 10:
            vals.append(np.full(nplot, np.nan))
            continue
        vals.append(np.interp(grid, uu, yy, left=np.nan, right=np.nan))
    vals = np.asarray(vals)
    with np.errstate(all="ignore"):
        template = np.nanmedian(vals, axis=0)
    finite = np.isfinite(template)
    if finite.sum() < 20:
        raise ValueError(f"template has only {int(finite.sum())} finite points")
    if finite.sum() < nplot:
        template = np.interp(grid, grid[finite], template[finite])
    template = gaussian_filter1d(template, sigma=1.0, mode="nearest")
    return grid, template


@dataclass
class FitResult:
    delta: float
    err: float
    chi2: float
    ndata: int
    dof: int
    scale: float
    pinned: bool
    ok: bool
    reason: str = ""


def fit_shift(profile, grid, template, half, R):
    """Fit one residual phase shift and its Fisher error to a fitted template."""
    if isinstance(profile, tuple) and len(profile) == 3:
        u, y, w = profile
    else:
        u, y, w, n = np.asarray(profile).T
    fixed = np.abs(u) <= half
    u, y, w = u[fixed], y[fixed], w[fixed]
    ndata = len(u)
    if ndata < 20:
        return FitResult(np.nan, np.nan, np.nan, ndata, 0, np.nan, False, False,
                         "too few bins in window")
    dT = np.gradient(template, grid)

    def evaluate(delta, full=False):
        t = np.interp(u - delta, grid, template, left=np.nan, right=np.nan)
        m = np.isfinite(t)
        if m.sum() < 15:
            return (1e30, np.nan, np.nan) if not full else (1e30, np.nan, np.nan)
        tt = t[m]
        yy = y[m]
        ww = w[m]
        X = np.column_stack([np.ones_like(tt), tt])
        XT = X.T * ww
        try:
            beta = np.linalg.solve(XT @ X, XT @ yy)
        except np.linalg.LinAlgError:
            return (1e30, np.nan, np.nan)
        r = yy - X @ beta
        chi = float(np.sum(ww * r * r))
        return chi, float(beta[0]), float(beta[1])

    coarse = np.linspace(-R, R, 81)
    vals = np.array([evaluate(d)[0] for d in coarse])
    if not np.isfinite(vals).any() or vals.min() >= 1e29:
        return FitResult(np.nan, np.nan, np.nan, ndata, 0, np.nan, False, False,
                         "chi-square unavailable")
    k = int(np.argmin(vals))
    best = float(coarse[k])
    hh = float(coarse[1] - coarse[0]) * 2.0
    lo, hi = max(-R, best - hh), min(R, best + hh)
    res = minimize_scalar(lambda d: evaluate(d)[0], bounds=(lo, hi),
                          method="bounded", options={"xatol": 1e-8})
    delta = float(res.x)
    chi, a, b = evaluate(delta)
    dof = max(1, ndata - 3)
    red = chi / dof
    scale = max(1.0, math.sqrt(red)) if np.isfinite(red) else float("nan")
    pinned = bool(abs(delta) > 0.985 * R)
    ok = True
    reason = ""
    if not np.isfinite(delta) or not np.isfinite(chi):
        ok, reason = False, "non-finite fit"
        err = np.nan
    elif pinned:
        ok, reason = False, "shift pinned at search boundary"
        err = np.nan
    elif b <= 0 or not np.isfinite(b):
        ok, reason = False, f"non-positive template scale ({b:.3g})"
        err = np.nan
    else:
        # Fisher error for the profiled shift, with amplitude and offset
        # marginalised at the best solution.
        t = np.interp(u - delta, grid, template, left=np.nan, right=np.nan)
        dt = np.interp(u - delta, grid, dT, left=np.nan, right=np.nan)
        m = np.isfinite(t) & np.isfinite(dt)
        X = np.column_stack([np.ones(m.sum()), t[m], -b * dt[m]])
        ww = w[m]
        XtW = X.T * ww
        try:
            cov = np.linalg.inv(XtW @ X)
            err = float(math.sqrt(max(cov[2, 2], 0.0)) * scale)
        except np.linalg.LinAlgError:
            err = np.nan
        if not np.isfinite(err) or err <= 0:
            ok, reason = False, "invalid Fisher error"
            err = np.nan
    return FitResult(delta, err, chi, ndata, dof, scale, pinned, ok, reason)


def measure_type(profiles, center, init_shifts, half, R, iters=4):
    """Iteratively align folded sectors and return shift/error per sector."""
    sectors = [s for s in profiles if s in init_shifts
               and init_shifts[s] is not None and np.isfinite(init_shifts[s])]
    shifts = {s: float(init_shifts[s]) for s in sectors}
    history = []
    last_results = {}
    for it in range(iters):
        aligned = []
        used = []
        for s in sectors:
            ph, r, w = profiles[s]
            u = wrap(ph - center) - shifts[s]
            aligned.append((u, r, w))
            used.append(s)
        grid, template = build_template(aligned, half, R)
        changed = []
        for s, prof in zip(used, aligned):
            fr = fit_shift(prof, grid, template, half, R)
            if fr.ok:
                shifts[s] += fr.delta
                changed.append(abs(fr.delta))
            # If a sector fails at an intermediate iteration, leave its shift
            # unchanged; the final pass records the failure.
        history.append((it, float(np.median(changed)) if changed else float("nan")))
        last_results = dict(zip(used, [None] * len(used)))
    # Final template at converged alignment and one last fit for diagnostics.
    aligned = []
    used = []
    for s in sectors:
        ph, r, w = profiles[s]
        u = wrap(ph - center) - shifts[s]
        aligned.append((u, r, w))
        used.append(s)
    grid, template = build_template(aligned, half, R)
    out = {}
    for s, prof in zip(used, aligned):
        fr = fit_shift(prof, grid, template, half, R)
        if fr.ok:
            shifts[s] += fr.delta
        out[s] = dict(
            shift=float(shifts[s]),
            total_phase=float(center + shifts[s]),
            delta=fr.delta,
            err_phase=fr.err,
            chi2=fr.chi2,
            ndata=fr.ndata,
            dof=fr.dof,
            scale=fr.scale,
            pinned=fr.pinned,
            ok=fr.ok,
            reason=fr.reason,
        )
    return out, history


def eclipse_cycles(t, t0, P, center, half):
    """Cycle labels and mask for data inside the eclipse window.

    Cycle k labels the eclipse centred at phase `center` in orbital cycle
    k, i.e. time t0 + (k + center) P.  Returns (unique cycle count, mask, k).
    """
    q = (t - t0) / P - center
    k = np.floor(q + 0.5).astype(np.int64)
    diff = q - k
    within = np.abs(diff) <= half
    return int(len(np.unique(k[within]))), within, k
