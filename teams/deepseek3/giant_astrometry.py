"""Independent fits to Gaia DR4 EPOCH_ASTROMETRY for TIC 150085705.

Job 41-gpt-0-kill-giant.  The null is position + proper motion + parallax.
The orbit test adds four linear Thiele-Innes terms at a fixed period.
"""
from __future__ import annotations

import csv
import json
import pathlib

import numpy as np
import pandas as pd
from scipy.signal import find_peaks

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "giant"
GAIA = D / "gaia"
SEED = 150085705


def arr(s):
    return [x.strip() for x in s.strip().strip("()[]{}").split(",")]


def farr(s):
    return np.array([float(x) if x.lower() not in ("", "nan", "null") else np.nan for x in arr(s)])


def load_epoch():
    rows = []
    skipped = []
    with open(GAIA / "ASTROMETRY.csv", newline="", encoding="utf-8") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            try:
                psi = farr(r["scan_pos_angle"])
                w = farr(r["centroid_pos_al"])
                e = farr(r["centroid_pos_error_al"])
                u = np.array([x.strip().lower() in ("true", "1", "t") for x in arr(r["used_by_agis_al"])])
                tt = np.array([int(x) for x in arr(r["obs_time_tcb"])], dtype=float)
                pf = float(r["parallax_factor_al"])
            except Exception as exc:
                skipped.append((i, repr(exc)[:80]))
                continue
            excess = float(r["agis_source_excess_noise"]) if r["agis_source_excess_noise"].strip() else 0.0
            if not np.isfinite(pf):
                skipped.append((i, "non-finite pf"))
                continue
            # Drop the SkyMapper CCD (first element), whose centroid error is
            # documented to be underestimated.  Keep only AGIS-used CCDs.
            k = [
                j for j in range(1, 10)
                if u[j] and np.isfinite(w[j]) and np.isfinite(e[j]) and e[j] > 0
                and np.isfinite(psi[j])
                and abs(w[j]) < 100  # documented gross outliers
            ]
            if len(k) < 3:
                skipped.append((i, f"only {len(k)} good CCDs"))
                continue
            sig = np.sqrt(e[k] ** 2 + excess**2)
            wt = 1.0 / sig**2
            wm = float(np.sum(w[k] * wt) / np.sum(wt))
            ch = float(np.sum(((w[k] - wm) / sig) ** 2))
            sig_mean = float(np.sqrt(1.0 / np.sum(wt)))
            if len(k) > 1 and ch > len(k) - 1:
                sig_mean *= np.sqrt(ch / (len(k) - 1))
            t = float(np.mean(tt[k]) / 86400e9 - 1802.5 + float(r["obs_time_bary_corr"]) / 86400e9)
            rows.append(
                dict(
                    row=i, t=t, psi=float(np.mean(psi[k])),
                    w=wm, sig=sig_mean, nccd=len(k),
                    chi2_ccd=ch, excess=excess,
                    multipeak="t" in r["multipeak"].lower(),
                    gmag=float(r["g_mag"]) if r["g_mag"].strip() else np.nan,
                )
            )
    V = pd.DataFrame(rows).sort_values("t").reset_index(drop=True)
    return V, skipped


def design_null(t, psi_deg, pf, poly=1, tmid=None):
    if tmid is None:
        tmid = np.mean(t)
    y = (t - tmid) / 365.25
    s, c = np.sin(np.radians(psi_deg)), np.cos(np.radians(psi_deg))
    cols = [s, c, pf]
    for k in range(1, poly + 1):
        cols += [y**k * s, y**k * c]
    return np.array(cols).T


def kepler_xy(t, P, e, tp):
    M = 2 * np.pi * (t - tp) / P
    E = M.copy()
    for _ in range(30):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-13:
            break
    x = np.cos(E) - e
    y = np.sqrt(1 - e * e) * np.sin(E)
    return x, y


def orbit_design(t, psi_deg, P, e=0.0, tp=0.0):
    s, c = np.sin(np.radians(psi_deg)), np.cos(np.radians(psi_deg))
    x, y = kepler_xy(t, P, e, tp)
    # A*s+B*c times x and F*s+G*c times y: four linear Thiele-Innes terms.
    return np.column_stack([x * s, x * c, y * s, y * c])


def fit_linear(X, y, sig):
    A = X / sig[:, None]
    q, *_ = np.linalg.lstsq(A, y / sig, rcond=None)
    r = y - X @ q
    return q, r, float(np.sum((r / sig) ** 2))


def main():
    V, skipped = load_epoch()
    print("transits", len(V), "skipped", len(skipped), skipped[:5], flush=True)
    t = V.t.to_numpy(); w = V.w.to_numpy(); sig = V.sig.to_numpy(); psi = V.psi.to_numpy()
    # V.row indexes the CSV data rows in their original order.
    raw2 = pd.read_csv(GAIA / "ASTROMETRY.csv")
    pf = raw2.loc[V.row, "parallax_factor_al"].to_numpy(float)
    print("span", t.max() - t.min(), "median sig", np.median(sig), "min/max", sig.min(), sig.max(),
          "w rms", w.std(), "median nccd", np.median(V.nccd), flush=True)
    X0 = design_null(t, psi, pf, poly=1)
    q0, r0, chi20 = fit_linear(X0, w, sig)
    print("null chi2", chi20, "dof", len(t) - X0.shape[1], "red", chi20 / (len(t) - X0.shape[1]), flush=True)

    # Circular astrometric periodogram.
    fmin, fmax = 1 / 1000.0, 1 / 50.0
    freqs = np.linspace(fmin, fmax, 6000)
    periods = 1 / freqs
    s, c = np.sin(np.radians(psi)), np.cos(np.radians(psi))
    ph = 2 * np.pi * freqs[:, None] * (t - np.mean(t))[None, :]
    B = np.empty((len(freqs), len(t), 4))
    B[:, :, 0] = np.cos(ph) * s[None, :]
    B[:, :, 1] = np.cos(ph) * c[None, :]
    B[:, :, 2] = np.sin(ph) * s[None, :]
    B[:, :, 3] = np.sin(ph) * c[None, :]
    B /= sig[None, :, None]
    # Weighted projection matrix for null design.
    A0 = X0 / sig[:, None]
    PA = A0 @ np.linalg.pinv(A0)
    ww = w / sig
    rw = ww - PA @ ww
    Bp = B - np.einsum("nm,gmj->gnj", PA, B)
    S = np.einsum("gni,gnj->gij", Bp, Bp)
    z = np.einsum("gni,n->gi", Bp, rw)
    Sinv = np.linalg.pinv(S)
    dchi2 = np.einsum("gi,gij,gj->g", z, Sinv, z)
    print("circular max", float(dchi2.max()), "P", float(periods[np.argmax(dchi2)]),
          "at 299", float(dchi2[np.argmin(abs(periods - 299))]), flush=True)
    pk, _ = find_peaks(dchi2, height=8.0, prominence=1.0)
    order = pk[np.argsort(dchi2[pk])[::-1]]
    merged = []
    for i in order:
        P = periods[i]
        if all(abs(P - m[0]) / m[0] > 0.1 for m in merged):
            merged.append((float(P), float(dchi2[i])))
    print("top circular", merged[:20], flush=True)
    pd.DataFrame(dict(P=periods, freq=freqs, dchi2=dchi2)).to_csv(TEAM / "giant_astrometry_periodogram.csv", index=False)

    # Fit eccentric orbit at the RV period, with e and tp fixed from the
    # independent RV-only solution; all four orientation/amplitude terms free.
    th = np.load(D / "rv_global_theta.npy")
    P = np.exp(th[0]); tref = 800.0; tp = tref + th[1] * P; e = 0.95 / (1 + np.exp(-th[2]))
    Xorb = orbit_design(t, psi, P, e=e, tp=tp)
    Xfull = np.column_stack([X0, Xorb])
    q, r, chi2 = fit_linear(Xfull, w, sig)
    dchi2_rv = chi20 - chi2
    n_par = X0.shape[1] + 4
    print("RV-P,e,tp astro fit: P", P, "e", e, "tp", tp, "chi2", chi2, "dchi2", dchi2_rv,
          "coeff", q[-4:], "rms", np.sqrt(np.mean(r**2)), flush=True)
    # covariance of linear coefficients
    A = Xfull / sig[:, None]
    cov = np.linalg.inv(A.T @ A)
    co = q[-4:]
    cov4 = cov[-4:, -4:]
    # Approximate semi-major axis for a near-edge-on orbit:
    amp = float(np.sqrt(np.sum(co**2)))
    # delta method derivative
    grad = co / amp
    amp_err = float(np.sqrt(grad @ cov4 @ grad))
    print("a_phot approx", amp, "err", amp_err, flush=True)

    # Scan eccentric fixed e,tp model over P; this tests whether the
    # astrometric period agrees with RV without using its P.
    pgrid = np.linspace(290, 310, 801)
    peak = []
    for Pp in pgrid:
        Xp = np.column_stack([X0, orbit_design(t, psi, Pp, e=e, tp=tp)])
        _, _, ch = fit_linear(Xp, w, sig)
        peak.append(chi20 - ch)
    peak = np.array(peak)
    print("astro e,tp fixed P max", pgrid[peak.argmax()], peak.max(), "at RV", peak[np.argmin(abs(pgrid - P))], flush=True)
    pd.DataFrame(dict(P=pgrid, dchi2=peak)).to_csv(TEAM / "giant_astrometry_Pscan.csv", index=False)

    # Circular fit exactly at the RV period (for an independent amplitude).
    Xc = orbit_design(t, psi, P, e=0.0, tp=tp)
    qc, rc, chic = fit_linear(np.column_stack([X0, Xc]), w, sig)
    print("RV P circular chi2", chic, "dchi2", chi20 - chic, "amp", np.sqrt(np.sum(qc[-4:] ** 2)), flush=True)

    summary = dict(
        n_transits=len(t), span_days=float(t.max() - t.min()),
        median_sigma_mas=float(np.median(sig)), chi2_null=float(chi20),
        dof_null=int(len(t) - X0.shape[1]),
        P_circ=float(periods[np.argmax(dchi2)]), dchi2_circ_max=float(dchi2.max()),
        dchi2_circ_299=float(dchi2[np.argmin(abs(periods - 299))]),
        P_rv=float(P), e_rv=float(e), tp_rv=float(tp),
        dchi2_orb_rv=float(dchi2_rv), chi2_orb_rv=float(chi2),
        coeffs_rv=co.tolist(), cov4_rv=cov4.tolist(),
        a_phot_mas=amp, a_phot_err_mas=amp_err,
        P_scan_best=float(pgrid[peak.argmax()]), dchi2_scan_max=float(peak.max()),
        dchi2_circ_rvP=float(chi20 - chic),
    )
    (D / "astrometry_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    V.to_csv(TEAM / "giant_astrometry_transits.csv", index=False)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
