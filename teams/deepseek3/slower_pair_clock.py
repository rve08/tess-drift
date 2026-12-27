"""Independent eclipse-clock test of the claude2 slower_pairs claim for TIC 108039145."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "slower_pair"
a = pd.read_csv(D / "asassn_C.csv", comment="#")
a = a[(a.quality == 0) & (a.detected == 1)].copy()
a["t"] = a.bjd - 2457000.0
Pin = 0.87490


def one(band, KK=20):
    z = a[a.band == band].copy()
    t = z.t.to_numpy(); m = z.mag.to_numpy()
    t0 = np.median(t)
    ph = (t / Pin) % 1.0
    cols = [np.ones(len(t)), (t - t0) / 1000.0]
    for k in range(1, KK + 1):
        cols += [np.cos(2 * np.pi * k * ph), np.sin(2 * np.pi * k * ph)]
    X0 = np.column_stack(cols)
    q0 = np.linalg.lstsq(X0, m, rcond=None)[0]
    r0 = m - X0 @ q0
    der = np.zeros(len(t))
    for k in range(1, KK + 1):
        der += 2 * np.pi * k * (-q0[2 + 2 * (k - 1)] * np.sin(2 * np.pi * k * ph) + q0[3 + 2 * (k - 1)] * np.cos(2 * np.pi * k * ph))
    Psec = Pin * 86400.0
    res = []
    for Pout in np.geomspace(100, 5000, 800):
        cc = np.cos(2 * np.pi * (t - t0) / Pout)
        ss = np.sin(2 * np.pi * (t - t0) / Pout)
        X = np.column_stack([X0, der * cc / Psec, der * ss / Psec])
        q = np.linalg.lstsq(X, m, rcond=None)[0]
        r = m - X @ q
        dchi = float(r0 @ r0 - r @ r)
        amp = float(np.hypot(q[-2], q[-1]))
        res.append((Pout, dchi, amp))
    res = np.array(res)
    ib = np.argmax(res[:, 1])
    print(band, "n", len(t), "rms0", r0.std(), "best P", res[ib, 0], "dchi", res[ib, 1], "K_s", res[ib, 2], "K_km/s", res[ib, 2] * 2 * np.pi / (res[ib, 0] * 86400) * 1.495978707e8 / 1e5)
    # values at claim period and local profile
    for Ptest in [1702.0, 1750.0, res[ib, 0]]:
        j = np.argmin(abs(res[:, 0] - Ptest))
        print(band, "P", round(res[j, 0], 1), "dchi", round(res[j, 1], 2), "K_s", round(res[j, 2], 1), "phase amp km/s", round(res[j, 2] * 2 * np.pi / (res[j, 0] * 86400) * 1.495978707e8 / 1e5, 2))
    pd.DataFrame(res, columns=["Pout", "dchi", "K_s"]).to_csv(TEAM / f"slower_pair_periodogram_{band}.csv", index=False)
    return res


for band in ["g", "V"]:
    one(band)
