"""Exploration for 48-ds3-a: check the chi-square normalisation of the
TIC 108039145 slower-pair clock test (own code, own data).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from pathlib import Path

TEAM = Path(__file__).resolve().parent
D = TEAM / "cache" / "slower_pair"
a = pd.read_csv(D / "asassn_C.csv", comment="#")
a = a[(a.quality == 0) & (a.detected == 1)].copy()
a["t"] = a.bjd - 2457000.0
PIN = 0.87490


def design(t, ph, KK=20, camera=None):
    cols = [np.ones(len(t)), (t - np.median(t)) / 1000.0]
    names = ["const", "trend"]
    for k in range(1, KK + 1):
        cols += [np.cos(2 * np.pi * k * ph), np.sin(2 * np.pi * k * ph)]
    if camera is not None:
        for c in sorted(set(camera))[1:]:
            cols.append((camera == c).astype(float))
    return np.column_stack(cols)


def derivative(q, t, ph, KK=20):
    der = np.zeros(len(t))
    for k in range(1, KK + 1):
        der += 2 * np.pi * k * (
            -q[2 + 2 * (k - 1)] * np.sin(2 * np.pi * k * ph)
            + q[3 + 2 * (k - 1)] * np.cos(2 * np.pi * k * ph)
        )
    return der


def run(band, KK=20, camera_offsets=False, demean_camera=False,
        drift=False, quad=False, Pouts=None, verbose=True):
    z = a[a.band == band].copy()
    t = z.t.to_numpy(float)
    m = z.mag.to_numpy(float).copy()
    cam = z.camera.to_numpy()
    if demean_camera:
        for c in set(cam):
            m[cam == c] -= np.median(m[cam == c])
    ph = (t / PIN) % 1.0
    X0 = design(t, ph, KK, cam if camera_offsets else None)
    q0 = np.linalg.lstsq(X0, m, rcond=None)[0]
    r0 = m - X0 @ q0
    der = derivative(q0, t, ph, KK)
    tc = (t - np.median(t)) / 1000.0
    extra = []
    if drift:
        extra.append(der * tc)
    if quad:
        extra.append(der * tc ** 2)
    if extra:
        Xb = np.column_stack([X0] + extra)
        qb = np.linalg.lstsq(Xb, m, rcond=None)[0]
        rb = m - Xb @ qb
    else:
        Xb, qb, rb = X0, q0, r0
    rss_b = float(rb @ rb)
    dof_b = len(t) - np.linalg.matrix_rank(Xb)
    s2 = rss_b / dof_b
    if Pouts is None:
        Pouts = np.geomspace(100, 5000, 800)
    out = []
    Psec = PIN * 86400.0
    for Pout in Pouts:
        cc = np.cos(2 * np.pi * (t - t.min()) / Pout)
        ss = np.sin(2 * np.pi * (t - t.min()) / Pout)
        X = np.column_stack([Xb, der * cc / Psec, der * ss / Psec])
        q = np.linalg.lstsq(X, m, rcond=None)[0]
        r = m - X @ q
        draw = float(rb @ rb - r @ r)
        out.append((Pout, draw, draw / s2, float(np.hypot(q[-2], q[-1]))))
    out = np.array(out)
    if verbose:
        ib = np.argmax(out[:, 1])
        j = np.argmin(abs(out[:, 0] - 1750))
        print(f"{band} KK={KK} camoff={camera_offsets} demean={demean_camera} drift={drift} quad={quad}"
              f" n={len(t)} p={np.linalg.matrix_rank(Xb)} rms={rb.std():.5f} red={s2**0.5:.5f}"
              f" | best P={out[ib,0]:.1f} draw={out[ib,1]:.4f} dchi2={out[ib,2]:.2f} K={out[ib,3]:.0f}s"
              f" | 1750 draw={out[j,1]:.4f} dchi2={out[j,2]:.2f} K={out[j,3]:.0f}s")
    return (t, m, cam, out, Xb, rb, s2, der)


if __name__ == "__main__":
    for band in ["g", "V"]:
        for kw in [dict(), dict(demean_camera=True), dict(camera_offsets=True),
                   dict(camera_offsets=True, drift=True),
                   dict(camera_offsets=True, drift=True, quad=True),
                   dict(demean_camera=True, drift=True)]:
            run(band, **kw)
