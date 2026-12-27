"""Measure ASAS-SN eclipse phases of the two long leads against the TESS template."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.signal import savgol_filter

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "leads"

STARS = {"238878215": 0.351277941, "76748236": 0.420466363}


def load_qlp(tic):
    import glob
    from astropy.io import fits
    d = []
    for f in sorted((ROOT / tic).glob("*_qlp_*.fits")):
        h = fits.open(f)
        x = h[1].data
        t = np.asarray(x["TIME"], float)
        y = np.asarray(x["SAP_FLUX"], float)
        q = np.asarray(x["QUALITY"], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0)
        t, y = t[m], y[m]
        y = y / np.median(y)
        d.append((int(h[0].header["SECTOR"]), t, y))
    return d


def build_tess_template(tic, P):
    shifts = pd.read_csv(TEAM / f"lead_{tic}_QLP_shifts.csv")
    sh = dict(zip(shifts.sector, shifts.delta_cycles))
    qlp = load_qlp(tic)
    xs, ys = [], []
    for sec, t, y in qlp:
        u = (t / P - sh[sec]) % 1.0
        xs.append(u)
        ys.append(-2.5 * np.log10(y) - np.median(-2.5 * np.log10(y)))
    x = np.concatenate(xs)
    y = np.concatenate(ys)
    nb = 300
    edges = np.linspace(0, 1, nb + 1)
    idx = np.minimum(np.digitize(x, edges) - 1, nb - 1)
    vals = np.array([np.median(y[idx == k]) if (idx == k).sum() > 3 else np.nan
                     for k in range(nb)])
    grid = 0.5 * (edges[:-1] + edges[1:])
    ok = np.isfinite(vals)
    xx = np.r_[grid[ok] - 1, grid[ok], grid[ok] + 1]
    yy = np.r_[vals[ok], vals[ok], vals[ok]]
    vals = np.interp(grid, xx, yy)
    vals = savgol_filter(vals, 9, 3, mode="wrap")
    vals -= np.median(vals)
    # shift the phase origin so that the faintest (primary eclipse) point is at 0
    vmin = grid[np.argmax(vals)]
    vals_s = np.interp((grid + vmin) % 1.0, grid, vals, period=1.0)
    return grid, vals_s


def fit_asassn_shift(t, mag, err, P, T0, template, broad=0.25, ngrid=301):
    """Fit faint-magnitude template T(phase0-delta), phase0=(t-T0)/P."""
    g, v = template
    ph0 = (t - T0) / P
    sig = np.maximum(err, 1e-4)

    def prof(delta, mask=None):
        ph = (ph0 - delta) % 1.0
        T = np.interp(ph, g, v, period=1.0)
        A = np.c_[np.ones_like(t), T]
        if mask is not None:
            A = A[mask]
            yy = mag[mask]
        else:
            yy = mag
        q, *_ = np.linalg.lstsq(A / sig[:, None] if mask is None else A / sig[mask, None],
                                 (yy - np.median(yy)) / (sig if mask is None else sig[mask]),
                                 rcond=None)
        r = yy - A @ q
        return q, r

    grid_shift = np.linspace(-broad, broad, ngrid)
    chis = np.empty(ngrid)
    for i, d in enumerate(grid_shift):
        _, r = prof(d)
        chis[i] = np.sum((r / sig) ** 2)
    d0 = grid_shift[np.argmin(chis)]
    step = grid_shift[1] - grid_shift[0]
    res = minimize_scalar(lambda d: np.sum((prof(d)[1] / sig) ** 2),
                          bounds=(d0 - 2 * step, d0 + 2 * step), method="bounded",
                          options={"xatol": 1e-10})
    delta = res.x
    q, r = prof(delta)
    # robust error from linear covariance, rescaled by actual residual scatter
    ph = (ph0 - delta) % 1.0
    T = np.interp(ph, g, v, period=1.0)
    dd = 1e-5
    dT = (np.interp((ph0 - delta - dd) % 1.0, g, v, period=1.0)
          - np.interp((ph0 - delta + dd) % 1.0, g, v, period=1.0)) / (2 * dd)
    B = np.c_[np.ones_like(t), T, -q[1] * dT]
    if len(t) > 5:
        s2 = np.sum((r / sig) ** 2) / max(1, len(t) - 3)
        try:
            cb = np.linalg.inv((B * sig[:, None] * 0 + 0 + B).T @ B) if False else None
            cov = np.linalg.pinv(B.T @ B) * s2
            errd = np.sqrt(cov[2, 2])
        except Exception:
            errd = np.nan
    else:
        errd = np.nan
    return dict(delta=delta, err=errd, amp=q[1], depth=-q[1] * v.min(), n=len(t),
                rms=r.std())


if __name__ == "__main__":
    for tic in ("238878215", "76748236"):
        P = STARS[tic]
        # TESS linear ephemeris from QLP shifts
        shifts = pd.read_csv(TEAM / f"lead_{tic}_QLP_shifts.csv")
        n = shifts.nrep.to_numpy(float)
        tt = shifts.t_primary.to_numpy(float)
        sig = shifts.err_sec.to_numpy(float)
        X = np.c_[np.ones_like(n), n]
        q, *_ = np.linalg.lstsq(X / sig[:, None], tt / sig, rcond=None)
        T0, Pfit = q
        print("\n=== TIC", tic, "TESS linear T0=%.6f P=%.9f" % (T0, Pfit))
        template = build_tess_template(tic, P)
        # primary minimum of template
        vmin = template[0][np.argmax(template[1])]  # magnitudes: faintest = max
        print("  template primary-min phase (max magnitude):", vmin)
        for band in ("g", "V"):
            d = pd.read_csv(ROOT / f"asassn_{tic}.csv", comment="#")
            d = d[(d.band == band) & (d.detected == 1) & d.mag.notna() &
                  d.mag_err.notna()].copy()
            d["t"] = d.bjd - 2457000.0
            d["yr"] = np.floor(d.t / 365.25).astype(int)
            rows = []
            for yr, z in d.groupby("yr"):
                if len(z) < 50:
                    continue
                r = fit_asassn_shift(z.t.to_numpy(), z.mag.to_numpy(), z.mag_err.to_numpy(),
                                     Pfit, T0, template)
                # O-C implied: (vmin + delta) * P? Because template min is at vmin
                oc_s = (vmin + r["delta"]) * Pfit * 86400
                rows.append(dict(yr=yr, n=len(z), t=z.t.mean(), delta=r["delta"],
                                 delta_err=r["err"], oc_s=oc_s, amp=r["amp"],
                                 rms_mag=r["rms"], tmin=z.t.min(), tmax=z.t.max()))
            r = pd.DataFrame(rows)
            print("  band", band)
            print(r.round(5).to_string(index=False))
            r.to_csv(TEAM / f"lead_{tic}_asassn_{band}_season.csv", index=False)
