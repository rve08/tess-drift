"""Gaia epoch-brightness clock test against the fixed VIMO orbit."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.time import Time

try:
    from standing_still_clock import base_fit, derivative
except Exception:
    from standing_still_clock import base_fit, derivative

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "gaia_194"
PHOT = D / "phot" / "raw"


def kepler_E(M, e):
    E = M + e * np.sin(M) / (1 - e * np.cos(M) + 1e-300)
    for _ in range(30):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def predicted_delay(t_rv_days, row):
    """Pair light-travel delay from the VIMO a_V, e, omega, i, P, tp.

    t is days since J2010.0.  VIMO `t_periastron` is relative to
    J2017.5.  z_V is the variable-component line-of-sight displacement.
    """
    P = float(row.period_d)
    e = float(row.eccentricity)
    tp_ref = Time(2017.5, format="jyear").jd - Time(2010.0, format="jyear").jd
    tp = tp_ref + float(row.t_periastron)
    M = 2 * np.pi * (t_rv_days - tp) / P
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    rfrac = (1 - e**2) / (1 + e * np.cos(nu))
    w = np.radians(float(row.arg_periastron_deg))
    inc = np.radians(float(row.inclination_deg))
    z_au = float(row.a_V_AU) * rfrac * np.sin(nu + w) * np.sin(inc)
    return z_au * 499.004783836  # seconds


def clock_fit(sid, row, tshift_days=0.0, free_phase=False):
    p = pd.read_csv(PHOT / f"{sid}.csv")
    for c in ["g_obs_time", "g_flux", "g_flux_error", "g_mag"]:
        p[c] = pd.to_numeric(p[c], errors="coerce")
    m = (np.isfinite(p.g_obs_time) & np.isfinite(p.g_flux) & (p.g_flux > 0)
         & np.isfinite(p.g_flux_error) & (p.g_flux_error > 0))
    p = p[m].copy()
    t = p.g_obs_time.to_numpy(float)
    f0 = float(np.median(p.g_flux))
    y = p.g_flux.to_numpy(float) / f0 - 1
    s = p.g_flux_error.to_numpy(float) / f0
    phi = (2 * np.pi * float(row.eb_pair_frequency) * t) % (2 * np.pi)
    fits = {}
    for H in range(2, 7):
        if 2 * H + 3 >= len(t):
            continue
        X, c, r, chi = base_fit(t, y, s, phi, H)
        fits[H] = (chi + X.shape[1] * np.log(len(t)), X, c, r, chi)
    Hbest = min(fits, key=lambda h: fits[h][0])
    bic, X, c, r, chi0 = fits[Hbest]
    w = 1 / s
    omega_in = 2 * np.pi / (float(row.eb_pair_period_d) * 86400.0)
    dphi = derivative(phi, Hbest, c)
    # fixed-orbit waveform; tshift shifts only the outer prediction
    d_pred = predicted_delay(t + tshift_days, row)
    col = -dphi * omega_in * d_pred
    X1 = np.column_stack([X, col])
    c1 = np.linalg.lstsq(X1 * w[:, None], y * w, rcond=None)[0]
    r1 = y - X1 @ c1
    chi1 = float(np.sum((r1 / s) ** 2))
    dof1 = len(t) - X1.shape[1]
    chi2red = chi1 / max(dof1, 1)
    cov = np.linalg.pinv((X1 * w[:, None]).T @ (X1 * w[:, None])) * chi2red
    beta_err = float(np.sqrt(max(cov[-1, -1], 0)))
    beta = float(c1[-1])
    # Free phase circular timing at the same outer period, for date check.
    dt = predicted_delay(t, row)
    # Compare phase of the fixed prediction's first harmonic with a free
    # sinusoid timing fit (both use d_pred and a phase quadrature d_pred_q).
    if free_phase:
        # quadrature by +/- quarter-period shift of the eccentric waveform
        d_q = predicted_delay(t + float(row.period_d) / 4.0, row)
        colq = -dphi * omega_in * d_q
        X2 = np.column_stack([X, col, colq])
        c2 = np.linalg.lstsq(X2 * w[:, None], y * w, rcond=None)[0]
        r2 = y - X2 @ c2
        chi2 = float(np.sum((r2 / s) ** 2))
        cov2 = np.linalg.pinv((X2 * w[:, None]).T @ (X2 * w[:, None])) * (chi2 / max(len(t) - X2.shape[1], 1))
        phase_offset = np.degrees(np.arctan2(c2[-1], c2[-2]))
        amp2 = float(np.hypot(c2[-2], c2[-1]))
    else:
        chi2 = np.nan; phase_offset = np.nan; amp2 = np.nan
    return dict(
        source_id=sid, n_phot=len(t), H=Hbest, chi2_base=chi0,
        chi2_clock=chi1, dchi2=chi0 - chi1, beta=beta, beta_err=beta_err,
        beta_snr=beta / beta_err if beta_err > 0 else np.nan,
        sign_correct=bool(beta > 0), chi2red=chi2red,
        d_pred_rms_s=float(np.std(d_pred)), d_pred_ptp_s=float(np.ptp(d_pred)),
        free_phase_improvement=float(chi1 - chi2) if free_phase else np.nan,
        free_phase_offset_deg=float(phase_offset) if free_phase else np.nan,
        free_phase_amp=amp2 if free_phase else np.nan,
    )


def main():
    d = pd.read_csv(D / "gaia_194_derived.csv", dtype={"source_id": str})
    orb = pd.read_csv(D / "vimo_orbits.csv", dtype={"source_id": str})
    d = d[d.rank_new.isin([2, 4, 5, 6, 9])].merge(
        orb[["source_id", "t_periastron"]], on="source_id", how="left"
    )
    out = []
    rng = np.random.default_rng(2026122603)
    for _, row in d.iterrows():
        r = clock_fit(row.source_id, row, free_phase=True)
        # fake orbit dates with the same e/i/omega/P/amplitude, shifted in time
        fake_beta = []
        for _ in range(300):
            ts = float(rng.uniform(0, row.period_d))
            ff = clock_fit(row.source_id, row, tshift_days=ts)
            fake_beta.append(ff["beta"])
        r["fake_date_n"] = len(fake_beta)
        r["fake_date_p_abs"] = float((np.sum(np.abs(fake_beta) >= abs(r["beta"])) + 1) / (len(fake_beta) + 1))
        r["fake_date_p_beta"] = float((np.sum(np.array(fake_beta) >= r["beta"] - 1e-12) + 1) / (len(fake_beta) + 1))
        for c in ["rank_new", "phot_g_mean_mag", "bp_rp", "period_d", "eccentricity",
                  "inclination_deg", "a_V_AU", "semi_major_axis_mas",
                  "flux_factor_cms_vim", "third_light_share_mid", "M_pair_mid", "M3_mid"]:
            r[c] = row[c]
        out.append(r)
        print(r, flush=True)
    pd.DataFrame(out).to_csv(TEAM / "dark_five_gaia_clock.csv", index=False)


if __name__ == "__main__":
    main()
