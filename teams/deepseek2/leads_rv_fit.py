"""Own fits to the Gaia DR4 epoch radial velocities of the two long leads."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
P_INNER = {"238878215": 0.35127664949341814, "76748236": 0.4205}


def load(tic):
    d = pd.read_csv(TEAM / "cache" / "leads" / f"lead_{tic}_RVS.csv")
    d = d[d["rv_validity_flag"].astype(str).str.lower() == "true"].copy()
    d = d[d["radial_velocity"].notna()].copy()
    d["t"] = d["obs_time_rv"] - 1802.5
    return d


def fit(Y, sig, cols, names):
    X = np.array(cols).T
    if sig is None:
        q, *_ = np.linalg.lstsq(X, Y, rcond=None)
        r = Y - X @ q
        return q, r, np.sum(r * r)
    q, *_ = np.linalg.lstsq(X / sig[:, None], Y / sig, rcond=None)
    r = Y - X @ q
    return q, r, np.sum((r / sig) ** 2)


if __name__ == "__main__":
    for tic in ("238878215", "76748236"):
        d = load(tic)
        print("\n=====", tic, "n", len(d), "time", d.t.min(), d.t.max())
        for excl in (False, True):
            z = d[d.outlier_status == 0] if excl else d
            t = z.t.to_numpy(float)
            y = z.radial_velocity.to_numpy(float)
            sig = z.radial_velocity_error.to_numpy(float)
            yr = (t - t.mean()) / 365.25
            print("\n  outlier_status==0:" if excl else "\n  all:", "n", len(z),
                  "rms", y.std())
            for deg in (0, 1, 2, 3):
                cols = [yr**k for k in range(deg + 1)]
                q, r, chi2 = fit(y, sig, cols, [f"a{k}" for k in range(deg + 1)])
                print(f"    poly deg {deg}: weighted chi2 {chi2:.1f} dof {len(y)-deg-1} "
                      f"unweighted rms {r.std():.2f} km/s, q={np.round(q,3)}")
            # sinusoid at inner period + linear trend
            P = P_INNER[tic]
            ph = 2 * np.pi * (t - 1802.0) / P
            cols = [np.ones_like(t), yr, np.cos(ph), np.sin(ph)]
            q, r, chi2 = fit(y, sig, cols, ["a0", "a1", "c", "s"])
            print("    linear + inner sine: chi2 %.1f rms %.2f K_in=%.2f q=%s"
                  % (chi2, r.std(), np.hypot(q[2], q[3]), np.round(q, 2)))
            # not excluding points is also useful for the trend-only fit below
        # best linear and quadratic slopes (all points)
        t = d.t.to_numpy(float)
        y = d.radial_velocity.to_numpy(float)
        sig = d.radial_velocity_error.to_numpy(float)
        yr = (t - t.mean()) / 365.25
        for deg in (1, 2):
            cols = [yr**k for k in range(deg + 1)]
            X = np.array(cols).T
            w = 1 / sig
            q, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
            cov = np.linalg.inv((X * w[:, None]).T @ (X * w[:, None]))
            r = y - X @ q
            s2 = np.sum((r / sig) ** 2) / (len(y) - X.shape[1])
            print(f"  all trend deg{deg}: q {np.round(q,3)} (scaled err) {np.round(np.sqrt(np.diag(cov)*s2),3)}")
