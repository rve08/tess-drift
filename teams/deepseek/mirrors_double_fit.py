"""Supplementary SB2 double-line RVS fits for the sparse-single-RVS targets."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "mirrors"
T0 = {"6125284724652588544": 956.8614, "1992934511195684096": 979.8785}
P = {"6125284724652588544": 7.8943794, "1992934511195684096": 14.9383903}


def fit_component(d, sid, which, H=1, trend=False):
    v = pd.to_numeric(d[f"radial_velocity_{which}"], errors="coerce")
    er = pd.to_numeric(d[f"radial_velocity_{which}_error"], errors="coerce")
    ok = d[f"rv_validity_flag_{which}"].astype(str).str.lower() == "true"
    t = pd.to_numeric(d.obs_time_rv, errors="coerce")
    m = ok & np.isfinite(v) & np.isfinite(er) & (er > 0) & np.isfinite(t)
    q = pd.DataFrame({"t": t[m], "v": v[m], "s": np.maximum(er[m], 0.1)}).sort_values("t")
    tt = q.t.to_numpy(float); yy = q.v.to_numpy(float); sig = q.s.to_numpy(float)
    w = 1 / sig
    phi = 2 * np.pi * (tt - (T0[sid] + 1802.5)) / P[sid]
    cols = [np.ones(len(tt))]
    for k in range(1, H + 1):
        cols += [np.cos(k * phi), np.sin(k * phi)]
    if trend:
        cols += [(tt - tt.mean()) / 365.25]
    X = np.column_stack(cols)
    c = np.linalg.lstsq(X * w[:, None], yy * w, rcond=None)[0]
    r = yy - X @ c
    dof = len(tt) - X.shape[1]
    chi2red = float(np.sum((r / sig) ** 2) / max(dof, 1))
    cov = np.linalg.pinv((X * w[:, None]).T @ (X * w[:, None])) * chi2red
    se = np.sqrt(np.maximum(np.diag(cov), 0))
    return dict(
        source_id=sid, component=which, H=H, trend=trend, n=len(q),
        gamma=float(c[0]), A=float(c[1]), B=float(c[2]),
        sigmaA=float(se[1]), sigmaB=float(se[2]),
        amp=float(np.hypot(c[1], c[2])), B_over_sigma=float(c[2] / se[2]) if se[2] > 0 else np.nan,
        rms=float(np.std(r)), chi2red=chi2red,
    )


def main():
    rows = []
    for sid in T0:
        d = pd.read_csv(D / f"{sid}_RVS_DOUBLE.csv")
        for which in ("primary", "secondary"):
            for H, trend in ((1, False), (2, False), (1, True), (2, True)):
                r = fit_component(d, sid, which, H=H, trend=trend)
                rows.append(r)
                print(r, flush=True)
    pd.DataFrame(rows).to_csv(TEAM / "mirrors_double_fit.csv", index=False)


if __name__ == "__main__":
    main()
