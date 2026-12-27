"""Own Keplerian fits of Gaia single RVS speeds for six Orbital-type leads."""
import pathlib, json
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
RVS = TEAM / "cache" / "more_giants" / "rvs"
TREF = 1066.931585
DAY = 86400.0; G = 6.67430e-11; MSUN = 1.98847e30
res = pd.read_csv(TEAM / "more_giants.csv")
samp = pd.read_csv(TEAM / "more_giants_sample.csv", usecols=["source_id", "period", "eccentricity", "arg_periastron", "t_periastron", "solution_type"])


def kepler_E(M, e):
    E = M + e * np.sin(M) + 0.5 * e * e * np.sin(2 * M)
    for _ in range(60):
        f = E - e * np.sin(E) - M; fp = 1 - e * np.cos(E)
        dE = -f / fp; E = E + dE
        if np.max(np.abs(dE)) < 1e-12: break
    return E


def rvmodel(t, th):
    P, e, om, K, gam, M0 = th
    M = M0 + 2 * np.pi * (t - TREF) / P
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return gam + K * (np.cos(nu + om) + e * np.cos(om))


def fit_star(sid):
    # choose the raw_hit row with best p_rot (matching period in speeds)
    q = res[(res.source_id == sid) & (res.raw_hit == True)].copy()
    if len(q) == 0:
        return dict(source_id=sid, status="no_raw_hit_row")
    q = q.sort_values(["p_rot", "sn"], ascending=[True, False])
    row = q.iloc[0]
    P0 = float(row.period); e0 = float(row.eccentricity)
    # get Gaia elements for this row
    ss = samp[(samp.source_id == sid) & (np.abs(samp.period - P0) < 1e-3)]
    if len(ss) == 0:
        return dict(source_id=sid, status="no_gaia_row")
    sr = ss.iloc[0]
    om0 = np.deg2rad(float(sr.arg_periastron))
    f = RVS / f"{sid}.csv"
    d = pd.read_csv(f)
    ok = d["rv_validity_flag"].astype(bool) & np.isfinite(d.radial_velocity) & np.isfinite(d.radial_velocity_error)
    t = pd.to_numeric(d.obs_time_rv, errors="coerce").to_numpy(float)[ok.to_numpy()] - 1802.5
    v = d.radial_velocity.to_numpy(float)[ok.to_numpy()]
    er = d.radial_velocity_error.to_numpy(float)[ok.to_numpy()]
    if len(t) < 8:
        return dict(source_id=sid, status="few_rvs", n=int(len(t)))
    Tp = 936.875 + float(sr.t_periastron)
    M0g = 2 * np.pi * (TREF - Tp) / P0
    K0 = max(2.0, (np.percentile(v, 90) - np.percentile(v, 10)) / 2)
    rng = np.random.default_rng(1234)
    starts = []
    for _ in range(100):
        starts.append([P0 * (1 + rng.normal(0, 0.002)) if P0 > 0 else 300,
                       np.clip(e0 + rng.normal(0, 0.03), 0.001, 0.9),
                       om0 + rng.normal(0, 0.3), rng.uniform(0.5 * K0, 1.5 * K0),
                       np.median(v), M0g + rng.normal(0, 0.3)])
    bounds = ([max(1, P0 * 0.9), 0.0001, -20, 0, -1000, -50], [P0 * 1.1, 0.95, 20, 300, 1000, 50])
    best = None
    for x0 in starts:
        x0 = np.clip(x0, np.array(bounds[0]) + 1e-5, np.array(bounds[1]) - 1e-5)
        try:
            r = least_squares(lambda x: (v - rvmodel(t, x)) / er, x0, bounds=bounds,
                              max_nfev=3000, xtol=1e-12, ftol=1e-12, gtol=1e-12)
        except Exception:
            continue
        if best is None or r.cost < best.cost:
            best = r
    x = best.x
    rms = float(np.sqrt(np.mean((v - rvmodel(t, x)) ** 2)))
    fm = float(x[0] * DAY * (x[3] * 1000) ** 3 * (1 - x[1] ** 2) ** 1.5 / (2 * np.pi * G) / MSUN)
    return dict(source_id=sid, status="ok", n=int(len(t)), P=float(x[0]), e=float(x[1]),
                omega_deg=float(np.rad2deg(x[2]) % 360), K_kms=float(x[3]),
                gamma=float(x[4]), M0=float(x[5]), chi2=float(2 * best.cost),
                rms=rms, fm_derived=float(fm), raw_hit_row_p=float(row.p_rot),
                gaiaP=float(P0), gaiae=float(e0), gaiaom=float(np.rad2deg(om0) % 360),
                gaia_tperi=float(sr.t_periastron))


rows = []
for sid in ["5234355915860045568", "5934338136582685056", "4072838768640644480",
            "4675411792525569280", "5843371042809391744", "5933194270923372288"]:
    out = fit_star(int(sid))
    print(out, flush=True)
    rows.append(out)
pd.DataFrame(rows).to_csv(TEAM / "more_giants_rvs_fits.csv", index=False)
