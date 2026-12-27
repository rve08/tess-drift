"""Independent epoch-astrometry fit for the five VIMO candidates.

Uses each transit's weighted along-scan centroid, the Gaia Keplerian
elements, and the measured visit brightness.  Fits position, proper
motion, parallax, a_V and the brightness factor f_cms in one linear
least-squares model:

w = base + a_V * (1 - f_cms * Fbar/F(t)) * G(t).
"""
from __future__ import annotations

import math
import pathlib

import numpy as np
import pandas as pd
from astropy.time import Time

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "gaia_194"
REF_BTJD = Time(2017.5, format="jyear").jd - 2457000.0


def parse_arr(s):
    if not isinstance(s, str):
        return np.array([], dtype=float)
    s = s.strip().strip('"')
    if s.startswith("("):
        s = s[1:-1]
    out = []
    for x in s.split(","):
        x = x.strip()
        if x == "" or x.lower() == "nan":
            out.append(np.nan)
        elif x.lower() == "true":
            out.append(1.0)
        elif x.lower() == "false":
            out.append(0.0)
        else:
            try:
                out.append(float(x))
            except Exception:
                out.append(np.nan)
    return np.array(out, dtype=float)


def flatten(fp: pathlib.Path):
    d = pd.read_csv(fp)
    rows = []
    for _, r in d.iterrows():
        tarr = parse_arr(r.obs_time_tcb)
        psiarr = parse_arr(r.scan_pos_angle)
        warr = parse_arr(r.centroid_pos_al)
        err = parse_arr(r.centroid_pos_error_al)
        used = parse_arr(r.used_by_agis_al)
        ok = (
            (used > 0.5)
            & np.isfinite(tarr)
            & np.isfinite(warr)
            & np.isfinite(err)
            & (err > 0)
            & np.isfinite(psiarr)
        )
        if not ok.any():
            continue
        wgt = 1.0 / err[ok] ** 2
        t = (np.mean(tarr[ok]) + float(r.obs_time_bary_corr)) / 86400e9 - 1802.5
        psi = float(np.degrees(np.angle(np.mean(np.exp(1j * np.radians(psiarr[ok]))))))
        gmag = pd.to_numeric(r.g_mag, errors="coerce")
        rows.append(
            dict(
                transit_id=str(r.transit_id), t=float(t),
                w=float(np.sum(warr[ok] * wgt) / np.sum(wgt)),
                sig=float(1.0 / math.sqrt(np.sum(wgt))), psi=psi,
                pf=float(r.parallax_factor_al), g_mag=float(gmag) if np.isfinite(gmag) else np.nan,
                nccd=int(ok.sum()), blended=int(bool(r.blended)), multipeak=int(bool(r.multipeak)),
            )
        )
    return pd.DataFrame(rows)


def plane_position(t, orb):
    P = float(orb.period_d)
    e = float(orb.eccentricity)
    tp = REF_BTJD + float(orb.t_periastron)
    M = 2 * np.pi * (t - tp) / P
    E = M + e * np.sin(M) / (1 - e * np.cos(M) + 1e-300)
    for _ in range(40):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    rfrac = (1 - e**2) / (1 + e * np.cos(nu))
    w = np.radians(float(orb.arg_periastron_deg))
    O = np.radians(float(orb.Omega_deg))
    i = np.radians(float(orb.inclination_deg))
    px = rfrac * (np.cos(nu + w) * np.sin(O) + np.sin(nu + w) * np.cos(O) * np.cos(i))
    py = rfrac * (np.cos(nu + w) * np.cos(O) - np.sin(nu + w) * np.sin(O) * np.cos(i))
    return px, py


def fit_one(sid, orb):
    fp = ROOT / "astrometry" / "raw" / f"{sid}.csv"
    if not fp.exists():
        return dict(source_id=sid, astrom_ok=False, astrom_reason="no file")
    try:
        z = flatten(fp)
    except Exception as e:
        return dict(source_id=sid, astrom_ok=False, astrom_reason=f"flatten {e}")
    phot_fp = ROOT / "phot" / "raw" / f"{sid}.csv"
    if not phot_fp.exists():
        return dict(source_id=sid, astrom_ok=False, astrom_reason="no epoch photometry yet")
    phot = pd.read_csv(phot_fp, dtype={"transit_id": str})
    phot = phot.rename(columns={"g_flux": "g_flux_phot", "g_flux_error": "g_flux_error_phot",
                                "g_mag": "g_mag_phot"})
    phot = phot[["transit_id", "g_flux_phot", "g_flux_error_phot", "g_mag_phot"]]
    z["transit_id"] = z.transit_id.astype(str)
    phot["transit_id"] = phot.transit_id.astype(str)
    z = z.merge(phot, on="transit_id", how="inner")
    z = z[
        np.isfinite(z.g_mag_phot) & np.isfinite(z.g_flux_phot)
        & (z.g_flux_phot > 0) & np.isfinite(z.t)
        & np.isfinite(z.w) & (z.sig > 0)
    ].copy()
    if len(z) < 15:
        return dict(source_id=sid, astrom_ok=False, astrom_reason=f"too few transits {len(z)}")
    t = z.t.to_numpy(float)
    w = z.w.to_numpy(float)
    sig = z.sig.to_numpy(float)
    psi = np.radians(z.psi.to_numpy(float))
    pf = z.pf.to_numpy(float)
    x = (t - t.mean()) / 365.25
    base = np.column_stack(
        [np.sin(psi), np.cos(psi), x * np.sin(psi), x * np.cos(psi), pf]
    )
    px, py = plane_position(t, orb)
    G = px * np.sin(psi) + py * np.cos(psi)
    # Use the independent epoch-photometry flux of every matched transit.
    # Fbar is the average flux actually used by the VIMO processing and is
    # missing from the archive but tabulated in Arenou et al. Appendix.
    F = z.g_flux_phot.to_numpy(float)
    rf = float(orb.ref_flux_g_paper) if np.isfinite(orb.get("ref_flux_g_paper", np.nan)) else np.nan
    Fbar = rf if np.isfinite(rf) and rf > 0 else float(np.mean(F))
    Gf = G * (Fbar / F)
    wt = 1.0 / sig**2
    X0 = base
    X1 = np.column_stack([base, G, Gf])
    def fit(X):
        c = np.linalg.lstsq(X * np.sqrt(wt)[:, None], w * np.sqrt(wt), rcond=None)[0]
        r = w - X @ c
        return float(np.sum((r / sig) ** 2)), c, r
    chi0, c0, r0 = fit(X0)
    chi1, c1, r1 = fit(X1)
    dof = len(z) - X1.shape[1]
    chi2red = chi1 / max(dof, 1)
    cov = np.linalg.pinv((X1 / sig[:, None]).T @ (X1 / sig[:, None])) * chi2red
    se = np.sqrt(np.maximum(np.diag(cov)[-2:], 0))
    a_est = float(c1[-2])
    avf_est = float(-c1[-1])
    f_est = avf_est / a_est if abs(a_est) > 1e-8 else np.nan
    # Propagate the two-parameter covariance for f=-c2/c1.
    if abs(a_est) > 1e-12:
        grad = np.array([c1[-1] / a_est**2, -1.0 / a_est])  # wrt a, c2
        f_err = float(np.sqrt(max(grad @ cov[-2:, -2:] @ grad, 0)))
    else:
        f_err = np.nan
    return dict(
        source_id=sid, astrom_ok=True, astrom_reason="",
        n_transits=int(len(z)), n_ccd=np.median(z.nccd.to_numpy(float)),
        aV_astrom_mas=a_est, aV_astrom_err_mas=float(se[0]),
        f_cms_astrom=f_est, f_cms_astrom_err=f_err,
        aV_catalogue_mas=float(orb.semi_major_axis_mas),
        f_cms_catalogue=float(orb.flux_factor_cms_vim),
        aV_ratio=a_est / float(orb.semi_major_axis_mas) if float(orb.semi_major_axis_mas) else np.nan,
        f_cms_diff_sigma=(f_est - float(orb.flux_factor_cms_vim)) / f_err if f_err and np.isfinite(f_err) and f_err > 0 else np.nan,
        chi2_base=chi0, chi2_vimo_model=chi1, dchi2=chi0 - chi1, dof=dof,
        chi2red=chi2red,
        G_snr=float(c1[-2] / se[0]) if se[0] > 0 else np.nan,
        Gf_snr=float(c1[-1] / se[1]) if se[1] > 0 else np.nan,
        ref_flux_used=Fbar, median_phot_flux=float(np.median(F)),
    )


def main():
    d = pd.read_csv(ROOT / "gaia_194_derived.csv", dtype={"source_id": str})
    raw = pd.read_csv(ROOT / "vimo_orbits.csv", dtype={"source_id": str})
    best = d[d.rank_new <= 5].merge(
        raw[["source_id", "t_periastron"]], on="source_id"
    )
    rows = []
    for _, orb in best.iterrows():
        r = fit_one(str(orb.source_id), orb)
        for c in ["rank_new", "period_d", "flux_factor_cms_vim", "semi_major_axis_mas"]:
            r[c] = orb[c]
        print(r, flush=True)
        rows.append(r)
    pd.DataFrame(rows).to_csv(ROOT / "best5_astrometry_fit.csv", index=False)


if __name__ == "__main__":
    main()
