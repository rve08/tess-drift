"""62-ds-a: own dates for the 2027 third-star eclipses (from outerfit5 model + covariance)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.time import Time

import dm_sge_outerfit3 as O
import dm_sge_outerfit5 as O5
import dm_sge_outerfit4 as P4

TEAM = pathlib.Path(__file__).resolve().parent
q = np.r_[np.load(TEAM / "dm_sge_outerfit5_best.npy")[:9], 0.0].copy()
# residuals -> covariance
r = O5.resid5(q, True)
J = np.empty((len(r), len(q)))
eps = 1e-6
for i in range(len(q)):
    qp = q.copy(); qp[i] += eps
    J[:, i] = (O5.resid5(qp, True) - r) / eps
cov = np.linalg.pinv(J.T @ J) * (np.sum(r**2) / (len(r) - len(q)))
print("chi2", np.sum(r**2), "dof", len(r) - len(q), "diag err",
      np.round(np.sqrt(np.diag(cov)), 4))


def conj_series(P, e, om, Tp, u, tmin, tmax):
    nu = u - om
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    M = E - e * np.sin(E)
    t0 = Tp + P * M / (2 * np.pi)
    k0 = int(np.floor((tmin - t0) / P))
    k1 = int(np.ceil((tmax - t0) / P))
    ts = t0 + np.arange(k0, k1 + 1) * P
    return ts[(ts >= tmin) & (ts <= tmax)]


# which u is "front" (s54)?
t54 = 2790.735
nu54, _ = O.orbit(np.array([t54]), q[2], q[3], q[4], q[5])
u54 = (nu54[0] + q[4]) % (2 * np.pi)
print("u at s54:", np.degrees(u54))
ufront = np.pi / 2 if abs(u54 - np.pi / 2) < abs(u54 - 3 * np.pi / 2) else 3 * np.pi / 2
print("u_front =", np.degrees(ufront))

rng = np.random.default_rng(20261226)
draws = rng.multivariate_normal(q, cov, 1000)
rows = []
tmin = Time("2027-01-01T00:00:00", scale="utc").jd - 2457000
tmax = Time("2028-01-01T00:00:00", scale="utc").jd - 2457000
for i in range(len(draws)):
    P, e, om, Tp = draws[i, 2], draws[i, 3], draws[i, 4], draws[i, 5]
    if not (131 < P < 136 and 0 <= e < 0.5):
        continue
    for kind, u in [("front", ufront), ("behind", ufront + np.pi)]:
        for t in conj_series(P, e, om, Tp, u, tmin, tmax):
            rows.append(dict(draw=i, kind=kind, btjd=t))
df = pd.DataFrame(rows)
df.to_csv(TEAM / "dm_sge_forecast_draws.csv", index=False)
# nominal dates
nom = []
for kind, u in [("front", ufront), ("behind", ufront + np.pi)]:
    ts = conj_series(q[2], q[3], q[4], q[5], u, tmin, tmax)
    for t in ts:
        zone = df[df.kind == kind]
        # match nearest draw time to nominal
        if len(zone):
            near = zone[np.abs(zone.btjd - t) < 20]
            lo, hi = np.percentile(near.btjd, [16, 84]) if len(near) > 20 else (np.nan, np.nan)
        else:
            lo = hi = np.nan
        utc = Time(t + 2457000, format="jd", scale="tdb").utc
        print("%s  BTJD %.3f  UTC %s  (-%.2f/+%.2f d)" %
              (kind, t, utc.iso[:16], t - lo if np.isfinite(lo) else np.nan,
               hi - t if np.isfinite(hi) else np.nan))
        nom.append(dict(kind=kind, btjd=t, utc=utc.iso, err_minus_d=t - lo if np.isfinite(lo) else np.nan,
                        err_plus_d=hi - t if np.isfinite(hi) else np.nan))
pd.DataFrame(nom).to_csv(TEAM / "dm_sge_forecast_2027.csv", index=False)
