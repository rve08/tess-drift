"""Independent Gaia-brightness eclipse-clock test for standing-still speed passes."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

from standing_still_analyze import load_rv

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "standing_still"
PHOT = ROOT / "phot"
C_KMS = 299792.458


def outer_coeffs(sid: str, freq_in: float, freq_out: float):
    q = load_rv(sid)
    t = q.t.to_numpy(float); y = q.v.to_numpy(float); sig = q.s.to_numpy(float)
    w = 1 / sig
    cols = [np.ones(len(t))]
    for k in (1, 2):
        cols += [np.sin(2 * np.pi * k * freq_in * t),
                 np.cos(2 * np.pi * k * freq_in * t)]
    cols += [np.cos(2 * np.pi * freq_out * t), np.sin(2 * np.pi * freq_out * t),
             np.cos(4 * np.pi * freq_out * t), np.sin(4 * np.pi * freq_out * t)]
    X = np.column_stack(cols)
    c = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    return c[-4:]


def predicted_u(t_days: np.ndarray, freq_out: float, coef: np.ndarray) -> np.ndarray:
    """Integrate outer Fourier RV in km/s over time (days -> seconds)."""
    w = 2 * np.pi * freq_out
    a1, b1, a2, b2 = coef
    return 86400.0 * (
        a1 / w * np.sin(w * t_days) - b1 / w * np.cos(w * t_days)
        + a2 / (2 * w) * np.sin(2 * w * t_days)
        - b2 / (2 * w) * np.cos(2 * w * t_days)
    )


def fourier_design(phi, H, t, drift=True):
    cols = [np.ones(len(phi))]
    for k in range(1, H + 1):
        cols += [np.cos(k * phi), np.sin(k * phi)]
    X = np.column_stack(cols)
    if drift:
        X = np.column_stack([X, (t - t.mean()) / 365.25])
    return X


def derivative(phi, H, c):
    out = np.zeros(len(phi))
    for k in range(1, H + 1):
        ck = c[1 + 2 * (k - 1)]
        sk = c[2 + 2 * (k - 1)]
        out += k * (-ck * np.sin(k * phi) + sk * np.cos(k * phi))
    return out


def base_fit(t, y, s, phi, H):
    w = 1 / s
    X = fourier_design(phi, H, t, True)
    c = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    # rebuild the derivative-based linear phase-drift column once
    d = derivative(phi, H, c)
    X = np.column_stack([X[:, :-1], -d * (t - t.mean()) / 365.25])
    c = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    r = y - X @ c
    chi = float(np.sum((r / s) ** 2))
    return X, c, r, chi


def run_one(row: pd.Series) -> dict:
    sid = str(row.source_id)
    f_in = float(row.freq_in)
    f_out = 1.0 / float(row.best_period_d)
    p = pd.read_csv(PHOT / f"{sid}.csv")
    for c in ["g_obs_time", "g_flux", "g_flux_error", "g_mag"]:
        p[c] = pd.to_numeric(p[c], errors="coerce")
    m = np.isfinite(p.g_obs_time) & np.isfinite(p.g_flux) & (p.g_flux > 0) & np.isfinite(p.g_flux_error) & (p.g_flux_error > 0)
    p = p[m].copy()
    t = p.g_obs_time.to_numpy(float)
    f0 = float(np.median(p.g_flux))
    y = p.g_flux.to_numpy(float) / f0 - 1.0
    s = p.g_flux_error.to_numpy(float) / f0
    phi = (2 * np.pi * f_in * t) % (2 * np.pi)
    # H=2..6 by BIC, each with a linear phase-drift column.
    fits = {}
    for H in range(2, 7):
        if 2 * H + 3 >= len(t):
            continue
        X, c, r, chi = base_fit(t, y, s, phi, H)
        bic = chi + X.shape[1] * np.log(len(t))
        fits[H] = (bic, X, c, r, chi)
    Hbest = min(fits, key=lambda h: fits[h][0])
    bic, X, c, r, chi0 = fits[Hbest]
    dof0 = len(t) - X.shape[1]
    # Outer predicted displacement and the rule's opposite-sign delay.
    oc = outer_coeffs(sid, f_in, f_out)
    u = predicted_u(t, f_out, oc)
    d_pred = -u / C_KMS  # seconds; positive = pair late when third near side
    dphi = derivative(phi, Hbest, c)
    # F(phi - omega_in * delta_t) = F(phi) - F'(phi) * omega_in * delta_t
    omega_in = 2 * np.pi / (1.0 / f_in * 86400.0)
    col = -dphi * omega_in * d_pred
    X1 = np.column_stack([X, col])
    w = 1 / s
    c1 = np.linalg.lstsq(X1 * w[:, None], y * w, rcond=None)[0]
    r1 = y - X1 @ c1
    chi1 = float(np.sum((r1 / s) ** 2))
    dof1 = len(t) - X1.shape[1]
    beta = float(c1[-1])
    # scaled covariance
    chi2red = chi1 / max(dof1, 1)
    cov = np.linalg.pinv((X1 * w[:, None]).T @ (X1 * w[:, None])) * chi2red
    beta_err = float(np.sqrt(max(cov[-1, -1], 0)))
    return dict(
        source_id=sid, is_control=bool(row.is_control),
        period_speed_d=float(row.best_period_d), p_speed=float(row.p_periodov),
        n_phot=len(t), H=Hbest, bic_best=float(bic),
        chi2_base=chi0, chi2_clock=chi1, delta_chi2=chi0 - chi1,
        beta=beta, beta_err=beta_err, beta_snr=beta / beta_err if beta_err > 0 else np.nan,
        sign_correct=bool(beta > 0),
        passes_clock=bool(beta / beta_err >= 3.0) if beta_err > 0 else False,
        chi2red=float(chi2red),
        u_rms_km=float(np.std(u)), u_ptp_km=float(np.ptp(u)),
        timing_pred_rms_s=float(np.std(d_pred)),
        speed_amp_km_s=float(np.sqrt((oc[0] ** 2 + oc[1] ** 2 + oc[2] ** 2 + oc[3] ** 2) / 2)),
    )


def main():
    d = pd.read_csv(TEAM / "standing_still_speed_results.csv", dtype={"source_id": str})
    passes = d[d.p_periodov <= 0.01].copy()
    rows = [run_one(r) for _, r in passes.iterrows()]
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "standing_still_clock_results.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
