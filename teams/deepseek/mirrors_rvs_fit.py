"""RVS sign fits for the three mirror targets (41-ds-b)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "mirrors"
T0 = {
    "6125284724652588544": 956.8614,
    "1992934511195684096": 979.8785,
    "5564191915075707904": 961.614,
}
PERIOD = {
    "6125284724652588544": 7.8943794,
    "1992934511195684096": 14.9383903,
    "5564191915075707904": 4.13274,
}


def fit_one(sid, H=2):
    p = pd.read_csv(D / f"{sid}_RVS_SINGLE.csv")
    valid = p.rv_validity_flag.astype(str).str.lower() == "true"
    v = pd.to_numeric(p.radial_velocity, errors="coerce")
    er = pd.to_numeric(p.radial_velocity_error, errors="coerce")
    t = pd.to_numeric(p.obs_time_rv, errors="coerce")
    m = valid & np.isfinite(v) & np.isfinite(er) & (er > 0) & np.isfinite(t)
    q = pd.DataFrame({"t": t[m], "v": v[m], "s": np.maximum(er[m], 0.1)})
    q = q.sort_values("t").reset_index(drop=True)
    out = {"source_id": sid, "n": len(q), "H": H,
           "sigmaB": np.nan, "B": np.nan, "A": np.nan,
           "amp": np.nan, "B_over_sigma": np.nan, "chi2red": np.nan}
    if len(q) < 4:
        return out
    t = q.t.to_numpy(float)
    y = q.v.to_numpy(float)
    sig = q.s.to_numpy(float)
    w = 1 / sig
    # obs_time_rv is days since J2010.0; BTJD = JD-2457000, and the
    # J2010.0 offset is 1802.5 d.
    t0rv = T0[sid] + 1802.5
    phi = 2 * np.pi * (t - t0rv) / PERIOD[sid]
    cols = [np.ones(len(t))]
    for k in range(1, H + 1):
        cols += [np.cos(k * phi), np.sin(k * phi)]
    X = np.column_stack(cols)
    c = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    r = y - X @ c
    dof = len(t) - X.shape[1]
    chi2 = float(np.sum((r / sig) ** 2))
    chi2red = chi2 / max(dof, 1)
    cov = np.linalg.pinv((X * w[:, None]).T @ (X * w[:, None])) * chi2red
    se = np.sqrt(np.maximum(np.diag(cov), 0))
    out.update(
        gamma=float(c[0]), A=float(c[1]), B=float(c[2]),
        sigmaA=float(se[1]), sigmaB=float(se[2]),
        amp=float(np.hypot(c[1], c[2])),
        B_over_sigma=float(c[2] / se[2]) if se[2] > 0 else np.nan,
        chi2red=float(chi2red), rms=float(np.std(r)),
    )
    return out


def main():
    rows = []
    for sid in T0:
        for H in (1, 2):
            r = fit_one(sid, H=H)
            r["label"] = f"H{H}"
            rows.append(r)
            print(r, flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "mirrors_rvs_fit.csv", index=False)


if __name__ == "__main__":
    main()
