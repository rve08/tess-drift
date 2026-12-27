"""Orbital line-up epochs from Gaia DR4 astrometric/spectroscopic rows.

All times are relative to Gaia J2016.0 (BTJD 388.5 = JD 2457388.5) unless a
BTJD is asked for.  Rule: rule_old_asas_discs.md.
"""
from __future__ import annotations

import numpy as np

BTJD_J2016 = 388.5
BTJD_ASAS_REF = -3629.5  # 2005.0


def raise_ecc_to_true(E, e):
    """True anomaly (rad) from eccentric anomaly (rad)."""
    return 2.0 * np.arctan2(np.sqrt(1.0 + e) * np.sin(E / 2.0),
                            np.sqrt(1.0 - e) * np.cos(E / 2.0))


def conj_times(P, tp, e, omega_deg):
    """Two line-up times (days rel. J2016.0) for f+omega=90 and 270 deg.

    Returns numpy array shape (2,); NaN when inputs invalid.
    """
    P = np.asarray(P, dtype=float)
    tp = np.asarray(tp, dtype=float)
    e = np.asarray(e, dtype=float)
    w = np.radians(np.asarray(omega_deg, dtype=float))
    out = []
    for k in (0, 1):
        f = (np.pi / 2.0 + k * np.pi) - w
        # E from f; atan2 handles any quadrant
        E = 2.0 * np.arctan2(np.sqrt(1.0 - e) * np.sin(f / 2.0),
                             np.sqrt(1.0 + e) * np.cos(f / 2.0))
        M = E - e * np.sin(E)
        out.append(tp + P * M / (2.0 * np.pi))
    return np.stack(out) if np.ndim(P) else np.array(out)


def conj_uncertainty(P, tp, e, omega_deg, P_err, tp_err, e_err, w_err,
                     t_ref=BTJD_ASAS_REF):
    """Return (t_ref two branches rel J2016, sigma_ref two branches) arrays."""
    tc = conj_times(P, tp, e, omega_deg)
    # numerical partials
    dw = 1e-3
    de = 1e-7
    dt_dw = (conj_times(P, tp, e, omega_deg + dw) -
             conj_times(P, tp, e, omega_deg - dw)) / (2.0 * dw)
    ee = np.clip(e + de, 0.0, 0.999999)
    em = np.clip(e - de, 0.0, 0.999999)
    dt_de = (conj_times(P, tp, ee, omega_deg) -
             conj_times(P, tp, em, omega_deg)) / (ee - em)
    var0 = (tp_err ** 2 + (dt_dw * w_err) ** 2 + (dt_de * e_err) ** 2)
    ncyc = np.round((t_ref - tc) / P)
    t_ref_conj = tc + ncyc * P
    var_ref = var0 + (ncyc * P_err) ** 2
    return t_ref_conj, np.sqrt(var_ref), tc


def conj_epoch_sigma(P, tp, e, omega_deg, tp_err, e_err, w_err):
    """Epoch-only timing uncertainty (no propagation of period error)."""
    dw = 1e-3
    de = 1e-7
    dt_dw = (conj_times(P, tp, e, omega_deg + dw) -
             conj_times(P, tp, e, omega_deg - dw)) / (2.0 * dw)
    ee = np.clip(e + de, 0.0, 0.999999)
    em = np.clip(e - de, 0.0, 0.999999)
    dt_de = (conj_times(P, tp, ee, omega_deg) -
             conj_times(P, tp, em, omega_deg)) / (ee - em)
    var0 = tp_err ** 2 + (dt_dw * w_err) ** 2 + (dt_de * e_err) ** 2
    return np.sqrt(var0)
