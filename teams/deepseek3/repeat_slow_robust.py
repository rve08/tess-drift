"""48-ds3-a robustness: leave-one-camera-out, leave-one-season-out and
error weighting for the TIC 108039145 g-band timing wave."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import repeat_slow_fakes as R

TEAM = Path(__file__).resolve().parent


def scan_subset(t, y, cam, weights=None):
    X, ph = R.base_design(t, cam)
    q = np.linalg.lstsq(X, y, rcond=None)[0]
    der = np.zeros(len(t))
    for k in range(1, R.KK + 1):
        der += 2 * np.pi * k * (
            -q[2 + 2 * (k - 1)] * np.sin(2 * np.pi * k * ph)
            + q[3 + 2 * (k - 1)] * np.cos(2 * np.pi * k * ph)
        )
    tc = (t - np.median(t)) / 1000.0
    X = np.column_stack([X, der * tc])
    q = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ q
    dof = len(t) - np.linalg.matrix_rank(X)
    s2 = float(r @ r / dof)
    if weights is not None:
        sw = np.sqrt(weights)
        Xw = X * sw[:, None]
        yw = y * sw
        derw = der * sw
        Qw, _ = np.linalg.qr(Xw)
        s2w = float((yw - Qw @ (Qw.T @ yw)) @ (yw - Qw @ (Qw.T @ yw))) / (len(y) - Xw.shape[1])
        sc = R.Scan(t, X * sw[:, None], derw) if False else None
        # reuse Scan by passing the weighted arrays
        class WScan:
            pass
        sc = R.Scan.__new__(R.Scan)
        sc.N = len(t)
        sc.Q = Qw
        sc.V = np.empty((len(R.PGRID), sc.N, 2))
        sc.Ginv = np.empty((len(R.PGRID), 2, 2))
        p0 = t - t.min()
        Psec = R.PIN * 86400.0
        for i, P in enumerate(R.PGRID):
            cc = np.cos(2 * np.pi * p0 / P)
            ss = np.sin(2 * np.pi * p0 / P)
            U = np.column_stack([derw * cc / Psec, derw * ss / Psec])
            V = U - Qw @ (Qw.T @ U)
            sc.V[i] = V
            sc.Ginv[i] = np.linalg.inv(V.T @ V)
        d = sc.delta_many(yw[:, None])[0]
        s2base = s2w
    else:
        sc = R.Scan(t, X, der)
        d = sc.delta_many(y[:, None])[0]
        s2base = s2
    imax = int(np.argmax(d))
    return dict(n=len(t), Pbest=float(R.PGRID[imax]),
                dchi2_best=float(d[imax] / s2base),
                dchi2_1750=float(d[R.IDX_1750] / s2base),
                dchi2_1702=float(d[R.IDX_1702] / s2base),
                rms=float(np.sqrt(s2)),
                dof=int(dof))


def main():
    t, y, cam = R.load_band("g")
    out = {}
    out["all"] = scan_subset(t, y, cam)
    out["leave_camera_out"] = {
        c: scan_subset(t[cam != c], y[cam != c], cam[cam != c]) for c in sorted(set(cam))
    }
    year = np.floor((t - t.min()) / 365.25).astype(int)
    out["leave_year_out"] = {
        str(int(yr)): scan_subset(t[year != yr], y[year != yr], cam[year != yr])
        for yr in sorted(set(year))
    }
    # weighting with per-point mag_err + jitter solved so red chi2 = 1
    a = pd.read_csv(R.D / "asassn_C.csv", comment="#")
    a = a[(a.quality == 0) & (a.detected == 1) & (a.band == "g")]
    assert len(a) == len(t) and np.allclose(a.bjd.to_numpy() - 2457000.0, t)
    e = a.mag_err.to_numpy(float)
    for jit in [0.0, 0.012, 0.016, 0.018]:
        w = 1.0 / (e ** 2 + jit ** 2)
        out[f"weight_jitter_{jit}"] = scan_subset(t, y, cam, w)
    (TEAM / "repeat_slow_robust.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
