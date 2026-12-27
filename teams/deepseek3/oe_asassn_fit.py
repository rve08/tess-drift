"""57-ds3-a: ASAS-SN g/V eclipse depths and colours per season (C1 + other telescope)."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from oe_lib import profile_avg  # noqa: E402

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "asassn"
raw = open(OUT / "asassn_47522728_lc.csv", encoding="utf8", errors="replace").read().splitlines()
h = [i for i, l in enumerate(raw) if not l.startswith("#")][0]
d = pd.read_csv(OUT / "asassn_47522728_lc.csv", skiprows=h)
q = d[(d.quality == 0) & (d.detected == 1) & np.isfinite(d.mag) & (d.mag > 0)
      & np.isfinite(d.mag_err) & (d.mag_err > 0)].copy()
q["t"] = q.bjd - 2457000.0
q["year"] = (2010 + (q.bjd - 2455197.5) / 365.25).astype(int)
P, T0 = 3.16320079, 1494.186042
PROT = 1.6343366
HP, NP = 0.03587, 2.08
# secondary shape: use a mid value h=0.036 d, n=2.5 (TESS S7 n_s=3.55 -> S88 1.2)
HS, NS = 0.036, 2.5
rows = []
for band in ["g", "V"]:
    db = q[q.band == band].copy()
    flux = 10 ** (-0.4 * (db.mag.values - db.mag.median()))
    sig = 0.4 * np.log(10) * flux * db.mag_err.values
    gp = profile_avg(db.t.values, T0, P, 0.001, HP, NP)
    gs = profile_avg(db.t.values, T0 + 0.5 * P, P, 0.001, HS, NS)
    for year, g in db.groupby("year"):
        if len(g) < 30:
            continue
        idx = g.index
        pos = db.index.get_indexer(idx)
        tt = db.t.values[pos]
        f = flux[pos]
        e = sig[pos]
        x = tt - tt.mean()
        w = 2 * np.pi / PROT
        X = np.column_stack([np.ones(len(tt)), x, np.cos(w * tt), np.sin(w * tt), -gp[pos], -gs[pos]])
        W = 1.0 / e
        A = X * W[:, None]
        beta, *_ = np.linalg.lstsq(A, f * W, rcond=None)
        res = f - X @ beta
        chi2 = np.sum((res / e) ** 2)
        dof = len(tt) - len(beta)
        s2 = max(1.0, chi2 / dof)
        cov = np.linalg.pinv(X.T @ (W[:, None] ** 2 * X)) * s2
        err = np.sqrt(np.maximum(np.diag(cov), 0))
        rows.append(dict(band=band, year=int(year), n=len(tt),
                         n_primary_near=int((np.minimum(((tt - T0) / P) % 1,
                                                1 - (((tt - T0) / P) % 1)) < 0.03).sum()),
                         n_sec_near=int((np.abs((((tt - T0) / P) % 1) - 0.5) < 0.03).sum()),
                         b0=float(beta[0]), e_b0=float(err[0]), slope_per_d=float(beta[1]),
                         amp_rot=float(np.hypot(beta[2], beta[3])),
                         depth_p=float(beta[4]), e_depth_p=float(err[4]),
                         depth_s=float(beta[5]), e_depth_s=float(err[5]),
                         chi2red=chi2 / dof, rms=float(np.std(res)),
                         median_mag=float(db.mag.median())))
out = pd.DataFrame(rows)
out.to_csv(OUT / "asassn_yeardepth.csv", index=False)
pd.set_option("display.width", 300)
print(out[["band", "year", "n", "n_primary_near", "n_sec_near", "depth_p", "e_depth_p",
           "depth_s", "e_depth_s", "amp_rot", "chi2red", "rms"]].to_string(index=False, float_format=lambda v: f"{v:8.3f}"))
# weighted linear trends of depth per band over years (1900d baseline style)
print("\nweighted depth trends by band:")
for band in ["g", "V"]:
    b = out[out.band == band].sort_values("year")
    if len(b) < 3:
        continue
    tt = b.year.values.astype(float)
    for col, ec in [("depth_p", "e_depth_p"), ("depth_s", "e_depth_s")]:
        ww = 1 / b[ec].values ** 2
        X = np.column_stack([np.ones(len(tt)), tt - tt.mean()])
        A = X.T @ (ww[:, None] * X)
        beta = np.linalg.solve(A, X.T @ (ww * b[col].values))
        cov = np.linalg.inv(A)
        print(band, col, "slope/yr", beta[1], "+-", np.sqrt(cov[1, 1]), "first", b[col].iloc[0],
              "last", b[col].iloc[-1], "chi2/dof",
              np.sum(ww * (b[col].values - X @ beta) ** 2) / max(len(tt) - 2, 1))
