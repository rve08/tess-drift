"""Fit Gaia single-line RVS visits of the five VIMO candidates.

The close pair's inner rhythm is projected with two harmonics at the Gaia
eclipsing period.  A fixed outer-orbit RV template from the VIMO elements
is then fitted; its sign/amplitude is compared with the predicted
variable-component and constant-companion semiamplitudes.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.time import Time

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "gaia_194"
AU_YR_KMS = 29.7846918


def kepler_E(M, e):
    E = M + e * np.sin(M) / (1 - e * np.cos(M) + 1e-300)
    for _ in range(30):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def outer_unit(t, P, e, tp, omega_deg):
    M = 2 * np.pi * (t - tp) / P
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    w = np.radians(omega_deg)
    # standard RV shape: + for an orbit whose ascending node convention
    # makes cos(nu+omega)+e cos omega positive along the line of sight.
    return np.cos(nu + w) + e * np.cos(w)


def fit_one(sid: str, orb: pd.Series) -> dict:
    p = pd.read_csv(ROOT / "rvs" / "raw" / f"{sid}.csv")
    valid = p["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    v = pd.to_numeric(p["radial_velocity"], errors="coerce")
    er = pd.to_numeric(p["radial_velocity_error"], errors="coerce")
    t = pd.to_numeric(p["obs_time_rv"], errors="coerce")
    keep = valid & np.isfinite(v) & np.isfinite(er) & (er > 0) & np.isfinite(t)
    q = p.loc[keep].copy()
    q["t"] = t[keep].to_numpy(float)
    q["v"] = v[keep].to_numpy(float)
    q["er"] = np.maximum(er[keep].to_numpy(float), 0.1)
    q = q.sort_values("t")
    out = {
        "source_id": sid, "n_rv_raw": len(p), "n_rv_valid": len(q),
        "rv_t_min": q.t.min() if len(q) else np.nan,
        "rv_t_max": q.t.max() if len(q) else np.nan,
        "rv_std": q.v.std() if len(q) > 1 else np.nan,
        "rv_med_err": q.er.median() if len(q) else np.nan,
        "n_inner_harm": 0, "inner_rms": np.nan,
        "K_outer_obs": np.nan, "K_outer_obs_err": np.nan,
        "K_outer_snr": np.nan, "outer_rms_after": np.nan,
        "K_variable_pred": np.nan, "K_companion_pred": np.nan,
        "outer_phase_match": "",
    }
    if len(q) < 8:
        return out
    t = q.t.to_numpy(float)
    y = q.v.to_numpy(float)
    sig = q.er.to_numpy(float)
    w = 1 / sig
    # Inner pair harmonics; H=2 when enough visits.
    H = 2 if len(q) >= 24 else 1
    out["n_inner_harm"] = H
    fin = float(orb.eb_pair_frequency)  # cycles/day
    cols = [np.ones(len(t))]
    for k in range(1, H + 1):
        cols += [np.sin(2 * np.pi * k * fin * t), np.cos(2 * np.pi * k * fin * t)]
    X0 = np.column_stack(cols)
    # Fit inner-only for the rms.
    c0 = np.linalg.lstsq(X0 * w[:, None], y * w, rcond=None)[0]
    r0 = y - X0 @ c0
    out["inner_rms"] = float(np.std(r0))
    # Add the fixed outer template.
    tp_ref = Time(2017.5, format="jyear").jd - Time(2010.0, format="jyear").jd
    tp = tp_ref + float(orb.t_periastron)
    unit = outer_unit(t, float(orb.period_d), float(orb.eccentricity), tp,
                      float(orb.arg_periastron_deg))
    X1 = np.column_stack([X0, unit])
    c1 = np.linalg.lstsq(X1 * w[:, None], y * w, rcond=None)[0]
    resid = y - X1 @ c1
    Kobs = float(c1[-1])
    rss = float(resid @ resid)
    dof = len(t) - X1.shape[1]
    chi2red = rss / max(dof, 1)
    cov = np.linalg.pinv((X1 * w[:, None]).T @ (X1 * w[:, None])) * chi2red
    Kerr = float(np.sqrt(max(cov[-1, -1], 0)))
    out["K_outer_obs"] = Kobs
    out["K_outer_obs_err"] = Kerr
    out["K_outer_snr"] = Kobs / Kerr if Kerr > 0 else np.nan
    out["outer_rms_after"] = float(np.std(resid))
    # Predicted semiamplitudes from the VIMO orbit and fixed-rule masses.
    a_v = float(orb.a_V_AU)
    P_yr = float(orb.period_d) / 365.25
    inc = np.radians(float(orb.inclination_deg))
    e = float(orb.eccentricity)
    kv = 2 * np.pi * a_v * np.sin(inc) / (P_yr * np.sqrt(1 - e**2)) * AU_YR_KMS
    mas = float(orb.M_pair_mid)
    m3 = float(orb.M3_mid)
    kc = kv * mas / m3
    out["K_variable_pred"] = float(kv)
    out["K_companion_pred"] = float(kc)
    if np.isfinite(Kobs) and np.isfinite(kv):
        # Compare the fitted signed K to the two expected signs.
        if Kobs > 0:
            out["outer_phase_match"] = "same_sign_as_variable_component"
        else:
            out["outer_phase_match"] = "opposite_sign_as_variable_companion"
    return out


def main() -> None:
    d = pd.read_csv(ROOT / "gaia_194_derived.csv", dtype={"source_id": str})
    best = d[d.rank_new <= 5].copy()
    orb_raw = pd.read_csv(ROOT / "vimo_orbits.csv", dtype={"source_id": str})
    best = best.merge(orb_raw[["source_id", "t_periastron"]], on="source_id", how="left")
    rows = []
    for _, orb in best.iterrows():
        r = fit_one(str(orb.source_id), orb)
        # Add nominal VIMO values for convenience.
        for c in ["period_d", "eccentricity", "inclination_deg", "semi_major_axis_mas",
                  "M_pair_mid", "M3_mid", "flux_factor_cms_vim",
                  "third_light_share_mid", "rank_new"]:
            r[c] = orb[c]
        rows.append(r)
        print(r, flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "best5_rvs.csv", index=False)


if __name__ == "__main__":
    main()
