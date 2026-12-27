"""ASAS-SN seasonal eclipse-phase fits for TIC 249892331 and 143603179."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.signal import savgol_filter

import short_data as sd

TEAM = pathlib.Path(__file__).resolve().parent

# linear ephemerides from the TESS shared-period fits in short_shared_oc.py
EPH = {
    "249892331": dict(P=3.016201692285514, T0p=0.023136462145416956,
                      T0s=1.531048078054779, c2=0.5),
    "143603179": dict(P=2.8776873639624787, T0p=1.7433345590807117,
                      T0s=0.6132233803518963,
                      c2=((0.6132233803518963 - 1.7433345590807117) / 2.8776873639624787) % 1),
}


def build_template(tic):
    """Magnitude template from the repaired QLP light curves, phase 0 = primary."""
    e = EPH[tic]
    P = e["P"]
    xs, ys = [], []
    for z in sd.load(tic, "QLP", repair=True):
        ph = ((z["t"] - e["T0p"]) / P) % 1.0
        m = -2.5 * np.log10(z["y"])
        m -= np.median(m)
        xs.append(ph)
        ys.append(m)
    x = np.concatenate(xs)
    y = np.concatenate(ys)
    nb = 400
    edges = np.linspace(0, 1, nb + 1)
    idx = np.minimum(np.digitize(x, edges) - 1, nb - 1)
    grid = 0.5 * (edges[:-1] + edges[1:])
    vals = np.array([np.median(y[idx == k]) if (idx == k).sum() > 4 else np.nan
                     for k in range(nb)])
    ok = np.isfinite(vals)
    xx = np.r_[grid[ok] - 1, grid[ok], grid[ok] + 1]
    yy = np.r_[vals[ok], vals[ok], vals[ok]]
    vals = np.interp(grid, xx, yy)
    vals = savgol_filter(vals, 9, 3, mode="wrap")
    vals -= np.median(vals)
    return grid, vals


def fit_season(t, mag, err, P, T0, grid, vals, center_phase=0.0, half=0.08,
               broad=0.05, guess=0.0):
    sig = np.maximum(err, 1e-4)
    ph0 = ((t - T0) / P) % 1.0
    u = ((ph0 - center_phase + 0.5) % 1.0) - 0.5
    m = np.abs(u) < half
    if m.sum() < 8:
        return None
    uu = u[m]
    yy = mag[m]
    sg = sig[m]

    def prof(delta, mask=None):
        T = np.interp((center_phase + uu - delta) % 1.0, grid, vals, period=1.0)
        A = np.c_[np.ones_like(uu), T]
        if mask is not None:
            A = A[mask]; Y = yy[mask]; S = sg[mask]
        else:
            Y = yy; S = sg
        q, *_ = np.linalg.lstsq(A / S[:, None], Y / S, rcond=None)
        r = Y - A @ q
        return q, r

    grid_shift = np.linspace(guess - broad, guess + broad, 161)
    chis = np.array([np.sum((prof(d)[1] / sg) ** 2) for d in grid_shift])
    d0 = grid_shift[np.argmin(chis)]
    step = grid_shift[1] - grid_shift[0]
    res = minimize_scalar(lambda d: np.sum((prof(d)[1] / sg) ** 2),
                          bounds=(d0 - 2 * step, d0 + 2 * step), method="bounded",
                          options={"xatol": 1e-10})
    delta = res.x
    q, r = prof(delta)
    chi2 = np.sum((r / sg) ** 2)
    # curvature error of delta (1 sigma from delta chi2 = 1)
    dd = 1e-4
    c0 = chi2
    cp = np.sum((prof(delta + dd)[1] / sg) ** 2)
    cm = np.sum((prof(delta - dd)[1] / sg) ** 2)
    curv = (cp + cm - 2 * c0) / dd**2
    err_d = np.sqrt(2 / max(curv, 1e-30))
    # empirical error from scaled residual chi2
    dof = max(1, len(yy) - 3)
    s = np.sqrt(chi2 / dof)
    return dict(delta=delta, err_formal=err_d, err_emp=err_d * s, amp=q[1],
                n=int(m.sum()), rms=r.std(), chi2=chi2, dof=int(m.sum() - 3),
                scaled_chi2=s * s, phase=center_phase)


if __name__ == "__main__":
    for tic in ("249892331", "143603179"):
        grid, vals = build_template(tic)
        print("\n=== TIC", tic, "template peak magnitude", vals.max(), "at",
              grid[np.argmax(vals)], "second phase", EPH[tic]["c2"])
        for band in ("g", "V"):
            d = pd.read_csv(TEAM / "cache" / "short" / f"asassn_{tic}.csv",
                            comment="#", low_memory=False)
            d = d[(d.band == band) & (d.detected == 1) & d.mag.notna() &
                  d.mag_err.notna()].copy()
            if len(d) == 0:
                continue
            d["t"] = d.bjd - 2457000.0
            d["yr"] = np.floor(d.t / 365.25).astype(int)
            print("\n  band", band, "N", len(d))
            rows = []
            for yr, z in d.groupby("yr"):
                if len(z) < 30:
                    continue
                P = EPH[tic]["P"]
                # primary phase: T0 = T0p; secondary: T0 = T0s
                for kind, T0 in (("p", EPH[tic]["T0p"]), ("s", EPH[tic]["T0s"])):
                    r = fit_season(z.t.to_numpy(), (z.mag - np.median(z.mag)).to_numpy(),
                                   z.mag_err.to_numpy(), P, T0, grid, vals,
                                   center_phase=0.0)
                    if r is None:
                        continue
                    rows.append(dict(yr=yr, type=kind, t=z.t.mean(), n=r["n"],
                                     delta=r["delta"], err_formal=r["err_formal"],
                                     err_emp=r["err_emp"], amp=r["amp"],
                                     rms=r["rms"], chi2r=r["scaled_chi2"]))
            r = pd.DataFrame(rows)
            if len(r):
                print(r.round(6).to_string(index=False))
                r.to_csv(TEAM / f"short_{tic}_asassn_{band}_season.csv", index=False)
