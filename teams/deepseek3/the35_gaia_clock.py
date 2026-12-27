"""54-ds3-a part 3a: Gaia single-brightness eclipse clock for the best 12.

Same linearised timing-residual construction as knh_gaia_clock.py (52-ds3b /
35-ds3): Fourier template in G at the Gaia inner-binary period, per-visit
timing residual dt = -(y-T)/T' * P_in, then a weighted linear fit of the VIMO
outer-orbit light-time curve A*K*g(t) plus a straight-line baseline.
"""
from __future__ import annotations

import json
import pathlib
from types import SimpleNamespace

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
DEEP = TEAM.parent / "deepseek" / "cache" / "gaia_194"
K0 = 499.004783836  # light seconds per AU


def kepler_g(t, P, e, tp, omega_deg, incl_deg):
    """(r/a) sin(nu+omega) sin i (dimensionless light-time curve)."""
    M = 2 * np.pi * (t - tp) / P
    M = np.mod(M, 2 * np.pi)
    E = M.copy()
    for _ in range(30):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < 1e-13:
            break
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = 1 - e * np.cos(E)
    return r * np.sin(nu + np.radians(omega_deg)) * np.sin(np.radians(incl_deg))


def wls(D, y, s):
    w = 1.0 / s
    co, *_ = np.linalg.lstsq(D * w[:, None], y * w, rcond=None)
    r = (y - D @ co) / s
    return float(r @ r), co, r


def fit_one(sid, orb_row, gs_row, eb_row):
    fp = DEEP / "phot" / "raw" / f"{sid}.csv"
    if not fp.exists():
        return dict(source_id=sid, clock="no Gaia epoch photometry")
    d = pd.read_csv(fp)
    t = pd.to_numeric(d.g_obs_time, errors="coerce").to_numpy(float) - 1802.5
    f = pd.to_numeric(d.g_flux, errors="coerce").to_numpy(float)
    e = pd.to_numeric(d.g_flux_error, errors="coerce").to_numpy(float)
    m = np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (f > 0) & (e > 0)
    t, f, e = t[m], f[m], e[m]
    if len(t) < 30:
        return dict(source_id=sid, clock="too few Gaia epochs", n_gaia=int(len(t)))
    med = np.median(f)
    y = f / med - 1.0
    s = e / med
    P_in = 1.0 / float(eb_row.frequency)
    phi = ((t - float(eb_row.reference_time)) * float(eb_row.frequency)) % 1.0
    # Fourier template, K by a residual-variance BIC (4..13).  A chi-square BIC
    # with the formal flux errors always chose K=13 because those errors
    # underestimate the real scatter (phot_metrics shows out_rms_over_err
    # 5-100), so the variance is profiled out instead.
    best = None
    for K in range(4, 14):
        cols = [np.ones(len(t))]
        for k in range(1, K + 1):
            cols += [np.cos(2 * np.pi * k * phi), np.sin(2 * np.pi * k * phi)]
        X = np.column_stack(cols)
        if X.shape[1] >= len(t) - 5:
            continue
        co = np.linalg.lstsq(X, y, rcond=None)[0]
        rss = float(np.sum((y - X @ co) ** 2))
        bic = len(t) * np.log(rss / len(t)) + X.shape[1] * np.log(len(t))
        if best is None or bic < best[0]:
            best = (bic, K, co, rss)
    if best is None:
        return dict(source_id=sid, clock="no template")
    bic, K, co, c2 = best
    T = np.full(len(t), co[0])
    dT = np.zeros(len(t))
    for k in range(1, K + 1):
        a, b = co[2 * k - 1], co[2 * k]
        ph = 2 * np.pi * k * phi
        T += a * np.cos(ph) + b * np.sin(ph)
        dT += ph * (-a * np.sin(ph) + b * np.cos(ph))
    slope90 = np.percentile(np.abs(dT), 90)
    sel = np.abs(dT) > 0.15 * slope90
    if sel.sum() < 20:
        return dict(source_id=sid, clock="too few high-slope epochs", n_used=int(sel.sum()))
    resid = y - T
    sc = 1.4826 * np.median(np.abs(resid[sel] - np.median(resid[sel])))
    sc_use = max(sc, np.median(s))
    dt = -(resid) / dT * P_in * 86400.0
    dterr = (sc_use / np.abs(dT)) * P_in * 86400.0
    tt, dd, ss = t[sel], dt[sel], dterr[sel]

    # VIMO outer orbit -> light-time curve in seconds
    P = float(orb_row.period_d)
    e_out = float(orb_row.eccentricity)
    tp = float(orb_row.t_periastron) + 936.875  # days since J2010 -> BTJD
    omega = float(orb_row.arg_periastron)
    inc = float(orb_row.inclination)
    aAU = float(orb_row.semi_major_axis) / float(gs_row.plx_c)
    Klt = K0 * aAU * np.sin(np.radians(inc))
    g = kepler_g(tt, P, e_out, tp, omega, inc)
    tm = (tt - tt.mean()) / 1000.0
    B = np.column_stack([np.ones(len(tt)), tm])
    chi_line, co_line, _ = wls(B, dd, ss)
    X = np.column_stack([B, Klt * g])
    chi_mod, co_mod, _ = wls(X, dd, ss)
    # covariance (invert X'WX)
    W = 1.0 / ss ** 2
    cov = np.linalg.inv(X.T @ (W[:, None] * X))
    scale = float(co_mod[2])
    scale_err = float(np.sqrt(max(cov[2, 2], 0)))
    dchi2 = float(chi_line - chi_mod)
    dbic = dchi2 - 3 * np.log(len(tt))
    # phase shift scan: shift the catalog g(t) by a time offset
    shifts = np.linspace(-0.5 * P, 0.5 * P, 241)
    chis = []
    for sh in shifts:
        gg = kepler_g(tt - sh, P, e_out, tp, omega, inc)
        chis.append(wls(np.column_stack([B, Klt * gg]), dd, ss)[0])
    chis = np.asarray(chis)
    j = int(np.argmin(chis))
    res = dict(
        source_id=sid, n_gaia=int(len(t)), n_used=int(sel.sum()), K_harm=int(K),
        template_rms=float(np.std(y - T)), emp_scatter=float(sc),
        chi2_line=chi_line, chi2_orbit=chi_mod, dchi2=dchi2, dbic=dbic,
        scale=scale, scale_err=scale_err,
        P_out_d=P, K_lt_s=Klt, e_out=e_out, incl=inc,
        best_shift_d=float(shifts[j]), best_shift_dchi2=float(chi_line - chis[j]),
        chi2_at_shift0=chi_mod,
    )
    return res


def main():
    r = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str})
    vet = pd.read_csv(TEAM / "the35_vet.csv", dtype={"source_id": str})
    orb = pd.read_csv(DEEP / "vimo_orbits.csv", dtype={"source_id": str})
    gs = pd.read_csv(TEAM / "cache" / "right_measure_194" / "extra_gaia_source.csv",
                     dtype={"source_id": str})
    eb = pd.read_csv(TEAM / "cache" / "right_measure_194" / "vari_eclipsing_binary_all.csv",
                     dtype={"source_id": str})
    x = r.merge(vet[["source_id", "stay"]], on="source_id", how="left")
    x = x[x.flag1_robust == True]

    # best 12 stayers by rank
    stay = vet[vet.stay == True].sort_values("rank_right").head(12)
    ids = stay.source_id.tolist()
    rows = []
    for sid in ids:
        q = x[x.source_id == sid].iloc[0]
        o = orb[orb.source_id == sid].iloc[0]
        e = eb[eb.source_id == sid].iloc[0]
        # build an orbit-row wrapper with period_d etc.
        orow = dict(period_d=float(o.period), eccentricity=float(o.eccentricity),
                    t_periastron=float(o.t_periastron),
                    arg_periastron=float(o.arg_periastron),
                    inclination=float(o.inclination),
                    semi_major_axis=float(o.semi_major_axis))
        gsrow = SimpleNamespace(plx_c=float(q.plx + q.plx_bias))
        res = fit_one(sid, SimpleNamespace(**orow), gsrow, e)
        res["rank_right"] = int(q.rank_right)
        rows.append(res)
        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items()}), flush=True)
        pd.DataFrame(rows).to_csv(TEAM / "the35_gaia_clock.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
