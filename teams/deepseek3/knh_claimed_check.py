"""Compare our own probe statistics at the claimed claude2 laps (after our fits)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "kill_next_hidden"
GAIA = CACHE / "gaia"
CLAIM = {
    "390299306": 1615.0, "190498704": 2695.0, "45813458": 1970.0,
    "32304746": 2326.0, "144637761": 6498.0, "122501841": 7000.0,
    "50492743": 1787.0, "278520683": 14000.0,
}
TGT = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str})
P_IN = dict(zip(TGT.ID, TGT.P_in.astype(float)))
SP = pd.read_csv(TEAM / "knh_speeds.csv", dtype={"tic": str}).set_index("tic")
TICS = ["390299306"] + [t for t in TGT.ID if t != "390299306"]


def kepler_E(M, e):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M) / (1.0 - e * np.cos(M) + 1e-300)
    for _ in range(25):
        dE = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E = E - dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def speed_fixedP(tic, P):
    d = pd.read_csv(GAIA / f"{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    q = d[m]
    t = q["obs_time_rv"].to_numpy(float) - 1802.5
    v = rv[m].to_numpy(float)
    s = np.maximum(er[m].to_numpy(float), 0.1)
    o = np.argsort(t); t, v, s = t[o], v[o], s[o]
    K = int(SP.loc[tic, "K_inner"])
    P_in = P_IN[tic]
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        a = 2 * np.pi * k * t / P_in
        cols += [np.cos(a), np.sin(a)]
    B = np.column_stack(cols)
    w = 1.0 / s

    def chi(ee, ph):
        M = 2 * np.pi * t / P + ph
        E = kepler_E(M, ee)
        den = 1 - ee * np.cos(E)
        C = np.cos(E) / den; S = np.sin(E) / den
        D = np.column_stack([B, C, S])
        co, *_ = np.linalg.lstsq(D * w[:, None], v * w, rcond=None)
        rr = (v - D @ co) * w
        return float(rr @ rr), co

    best = (np.inf, 0.0, 0.0)
    for ee in np.linspace(0, 0.85, 18):
        for ph in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            c, _ = chi(ee, ph)
            if c < best[0]:
                best = (c, ee, ph)
    # local refine e, phi at fixed P via Nelder-ish grid small
    from scipy.optimize import minimize
    r = minimize(lambda x: chi(min(max(x[0], 0), 0.85), x[1])[0],
                 [best[1], best[2]], method="Nelder-Mead",
                 options={"maxiter": 400, "xatol": 1e-6, "fatol": 1e-8})
    cfix = float(r.fun)
    efix = float(min(max(r.x[0], 0.0), 0.85))
    phifix = float(r.x[1] % (2 * np.pi))
    return cfix, efix, phifix, float(t.mean())


def gclk_fixedP(tic, P):
    import knh_gaia_clock as GC
    d = pd.read_csv(GAIA / f"gclk_{tic}_resid.csv")
    t = d.t.to_numpy(float); y = d.dt.to_numpy(float); s = d.err.to_numpy(float)
    B = GC.design_base(t)
    tmean = t.mean()
    best = (np.inf, 0.0, 0.0)
    for ee in np.linspace(0, 0.85, 18):
        for ph in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            b1, b2 = GC.orbit_cols(t, P, ee, ph, tmean)
            c, _, _ = GC.wls(np.column_stack([B, b1, b2]), y, s)
            if c < best[0]:
                best = (c, ee, ph)
    from scipy.optimize import minimize

    def fun(x):
        b1, b2 = GC.orbit_cols(t, P, min(max(x[0], 0), 0.85), x[1], tmean)
        return GC.wls(np.column_stack([B, b1, b2]), y, s)[0]

    r = minimize(fun, [best[1], best[2]], method="Nelder-Mead",
                 options={"maxiter": 400, "xatol": 1e-6, "fatol": 1e-8})
    return float(r.fun), float(min(max(r.x[0], 0), 0.85)), float(r.x[1] % (2 * np.pi)), float(tmean)


rows = []
for tic in TICS:
    claim = CLAIM[tic]
    r = dict(tic=tic, claim_P=claim)
    # speeds
    cfix, efix, phifix, tmean_s = speed_fixedP(tic, claim)
    best_speed = float(SP.loc[tic, "chi2_orbit"])
    base_par = float(SP.loc[tic, "chi2_par"])
    r["speed_best_P"] = float(SP.loc[tic, "P"])
    r["speed_dchi2_best_vs_par"] = float(base_par - best_speed)
    r["speed_dchi2_claim_vs_best"] = float(cfix - best_speed)
    r["speed_dchi2_claim_vs_par"] = float(base_par - cfix)
    r["speed_e_claim"] = float(SP.loc[tic, "e"])
    r["speed_e_fixed_claim"] = efix
    tperi0 = -phifix * claim / (2 * np.pi)
    r["speed_tperi_claim"] = tperi0 + np.round((tmean_s - tperi0) / claim) * claim
    # brightness clock at fixed claimed P
    gfix, gefix, gphifix, tmean_g = gclk_fixedP(tic, claim)
    r["gclk_e_fixed_claim"] = gefix
    r["gclk_chi2_fixed_claim"] = gfix
    r["gclk_tperi_claim"] = tmean_g - gphifix * claim / (2 * np.pi)
    # astrometry
    ap = pd.read_csv(CACHE / f"astro_scan_{tic}.csv")
    j = int(np.argmin(np.abs(ap.P_d - claim)))
    r["astro_best_P"] = float(ap.loc[ap.dchi2_circ.idxmax(), "P_d"])
    r["astro_best_dchi2"] = float(ap.dchi2_circ.max())
    r["astro_dchi2_claim"] = float(ap.dchi2_circ.iloc[j])
    r["astro_P_nearest"] = float(ap.P_d.iloc[j])
    # gaia brightness clock
    bp = pd.read_csv(GAIA / f"gclk_{tic}_profile.csv")
    jb = int(np.argmin(np.abs(bp.P - claim)))
    r["gclk_best_P"] = float(bp.loc[bp.dchi2.idxmax(), "P"])
    r["gclk_best_dchi2"] = float(bp.dchi2.max())
    r["gclk_dchi2_claim"] = float(bp.dchi2.iloc[jb])
    rows.append(r)
out = pd.DataFrame(rows)
out.to_csv(TEAM / "knh_claim_probe_check.csv", index=False)
print(out.to_string(index=False))
