"""Inject fake timing drifts into real light curves and measure recovery."""
from __future__ import annotations

import numpy as np

from timing import LightCurve

DAY = 86400.0


def _shift_curve(lc: LightCurve, dt_days: np.ndarray) -> LightCurve:
    """Move eclipse times later by dt(t): f_new(t) = f_old(t - dt)."""
    t = lc.time
    # interpolate each sector separately so we do not mix sector systematics
    flux = np.empty_like(lc.flux)
    err = np.empty_like(lc.flux_err)
    for sector in np.unique(lc.sector):
        sel = lc.sector == sector
        ts = t[sel]
        fs = lc.flux[sel]
        es = lc.flux_err[sel]
        src = ts - dt_days[sel]
        flux[sel] = np.interp(src, ts, fs, left=fs[0], right=fs[-1])
        err[sel] = np.interp(src, ts, es, left=es[0], right=es[-1])
    return LightCurve(t.copy(), flux, err, lc.sector.copy())


def quadratic_drift(lc: LightCurve, p2p_seconds: float) -> LightCurve:
    t = lc.time
    x = (t - t.min()) / max(t.max() - t.min(), 1e-6)
    # (2x-1)^2 runs from 1 at the ends to 0 in the middle: peak-to-peak = A
    dt = (p2p_seconds / DAY) * (2.0 * x - 1.0) ** 2
    return _shift_curve(lc, dt)


def sinusoidal_drift(lc: LightCurve, p2p_seconds: float, period_days: float) -> LightCurve:
    t = lc.time
    amp = 0.5 * p2p_seconds / DAY
    dt = amp * np.sin(2.0 * np.pi * (t - t.min()) / period_days)
    # shift so the injected O-C is a pure sinusoid around zero mean
    dt = dt - np.mean(dt)
    return _shift_curve(lc, dt)
