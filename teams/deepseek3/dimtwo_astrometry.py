"""Own raw Gaia DR4 epoch-astrometry / brightness fit for 48-ds3-b.

Generalises `dark_weight_astrometry.py` (job 46) to the two targets:
  TIC 23871462  / Gaia DR4 1498298211635183744
  TIC 146379120 / Gaia DR4 2976702439697559040
"""
from __future__ import annotations

import csv
import json
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize_scalar

import giant_astrometry as ga

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "two_dim" / "gaia"
SIDS = {"23871462": 1498298211635183744, "146379120": 2976702439697559040}


def load_epoch(path):
    """Same cuts as giant_astrometry.load_epoch but for an explicit file."""
    rows = []
    skipped = []
    with open(path, newline="", encoding="utf-8") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            try:
                psi = ga.farr(r["scan_pos_angle"])
                w = ga.farr(r["centroid_pos_al"])
                e = ga.farr(r["centroid_pos_error_al"])
                u = np.array([x.strip().lower() in ("true", "1", "t")
                              for x in ga.arr(r["used_by_agis_al"])])
                tt = np.array([int(x) for x in ga.arr(r["obs_time_tcb"])], dtype=float)
                pf = float(r["parallax_factor_al"])
            except Exception as exc:
                skipped.append((i, repr(exc)[:80]))
                continue
            excess = float(r["agis_source_excess_noise"]) if r["agis_source_excess_noise"].strip() else 0.0
            if not np.isfinite(pf):
                skipped.append((i, "non-finite pf"))
                continue
            k = [j for j in range(1, 10)
                 if u[j] and np.isfinite(w[j]) and np.isfinite(e[j]) and e[j] > 0
                 and np.isfinite(psi[j]) and abs(w[j]) < 100]
            if len(k) < 3:
                skipped.append((i, f"only {len(k)} good CCDs"))
                continue
            sig = np.sqrt(e[k] ** 2 + excess ** 2)
            wt = 1.0 / sig ** 2
            wm = float(np.sum(w[k] * wt) / np.sum(wt))
            ch = float(np.sum(((w[k] - wm) / sig) ** 2))
            sig_mean = float(np.sqrt(1.0 / np.sum(wt)))
            if len(k) > 1 and ch > len(k) - 1:
                sig_mean *= np.sqrt(ch / (len(k) - 1))
            t = float(np.mean(tt[k]) / 86400e9 - 1802.5
                      + float(r["obs_time_bary_corr"]) / 86400e9)
            rows.append(dict(row=i, t=t, psi=float(np.mean(psi[k])), w=wm,
                             sig=sig_mean, nccd=len(k), chi2_ccd=ch, excess=excess,
                             multipeak="t" in r["multipeak"].lower()))
    V = pd.DataFrame(rows).sort_values("t").reset_index(drop=True)
    return V, skipped


def analyse(tic, sid):
    rawA = pd.read_csv(D / f"{sid}_ASTROMETRY.csv")
    V, skipped = load_epoch(D / f"{sid}_ASTROMETRY.csv")
    V["transit_id"] = rawA.loc[V.row, "transit_id"].to_numpy()
    PH = pd.read_csv(D / f"{sid}_PHOTOMETRY.csv")
    M = V.merge(PH[["transit_id", "g_flux", "g_flux_error", "g_mag"]],
                on="transit_id", how="left")
    M = M[np.isfinite(M.g_flux) & (M.g_flux > 0)].copy()
    # excess noise was added per CCD by load_epoch; restore it once per transit
    sig_old = M.sig.to_numpy(float)
    excess = M.excess.to_numpy(float)
    sig = np.sqrt(sig_old ** 2 + (8.0 / 9.0) * excess ** 2)
    t = M.t.to_numpy(float)
    w = M.w.to_numpy(float)
    psi = M.psi.to_numpy(float)
    pf = rawA.loc[M.row, "parallax_factor_al"].to_numpy(float)
    F = M.g_flux.to_numpy(float)
    X0 = ga.design_null(t, psi, pf, poly=1)
    q0, r0, chi0 = ga.fit_linear(X0, w, sig)
    nss = pd.read_csv(D / f"{tic}_nss_two_body_orbit.csv").iloc[0]
    Pcat = float(nss.period)
    ecat = float(nss.eccentricity)
    tpcat = 936.875 + float(nss.t_periastron)
    incl = float(nss.inclination)
    deproj = float(np.sqrt(1 + np.cos(np.radians(incl)) ** 2))

    def fixed_shape(P=Pcat, e=ecat, tp=tpcat):
        Xo = ga.orbit_design(t, psi, P, e=e, tp=tp)
        qc, rc, chic = ga.fit_linear(np.column_stack([X0, Xo]), w, sig)

        def at(Fc):
            a = Fc / F - 1.0
            q, r, ch = ga.fit_linear(np.column_stack([X0, Xo * a[:, None]]), w, sig)
            return ch, q, r

        rr = minimize_scalar(lambda logF: at(np.exp(logF))[0],
                             bounds=(np.log(100.0), np.log(1e8)),
                             method="bounded", options={"xatol": 1e-9})
        Fc = float(np.exp(rr.x))
        ch, q, r = at(Fc)
        return dict(chi_const=float(chic), q_const=qc.tolist(),
                    ampTI_const=float(np.linalg.norm(qc[-4:])),
                    chi_bright=float(ch), Fcms=Fc, q_bright=q.tolist(),
                    ampTI_bright=float(np.linalg.norm(q[-4:])),
                    rms_bright=float(np.sqrt(np.mean(r * r))))

    fixed = fixed_shape()

    def resid_free(x, use_bright=True):
        P, e, tp, Fc = np.exp(x[0]), x[1], x[2], x[3]
        Xo = ga.orbit_design(t, psi, P, e=e, tp=tp)
        if use_bright:
            X = np.column_stack([X0, Xo * (Fc / F - 1.0)[:, None]])
        else:
            X = np.column_stack([X0, Xo])
        _, r, _ = ga.fit_linear(X, w, sig)
        return r

    bounds = ([np.log(Pcat * 0.3), 0.0, tpcat - 1.5 * Pcat, 10.0],
              [np.log(Pcat * 3.0), 0.9, tpcat + 1.5 * Pcat, 1e8])
    best = None
    starts = [np.array([np.log(Pcat), ecat, tpcat, fixed["Fcms"]]),
              np.array([np.log(Pcat), ecat, tpcat, 30000.0])]
    for x0 in starts:
        x0 = np.clip(x0, np.array(bounds[0]) + 1e-8, np.array(bounds[1]) - 1e-8)
        sol = least_squares(resid_free, x0, bounds=bounds, max_nfev=1000,
                            ftol=1e-12, xtol=1e-12, gtol=1e-12)
        if best is None or sol.cost < best.cost:
            best = sol
    x = best.x
    Pfit, efit, tpfit, Fcfit = np.exp(x[0]), x[1], x[2], x[3]
    Xo = ga.orbit_design(t, psi, Pfit, e=efit, tp=tpfit)
    qf, rf, chif = ga.fit_linear(
        np.column_stack([X0, Xo * (Fcfit / F - 1.0)[:, None]]), w, sig)
    ampTI = float(np.linalg.norm(qf[-4:]))
    a_var = ampTI / deproj

    # 1-sigma CI on F_cms with the catalog shape fixed.
    gridF = np.exp(np.linspace(np.log(10.0), np.log(1e8), 1200))
    Xo_cat = ga.orbit_design(t, psi, Pcat, e=ecat, tp=tpcat)
    chis = []
    for Fc in gridF:
        a = Fc / F - 1.0
        chis.append(ga.fit_linear(np.column_stack([X0, Xo_cat * a[:, None]]), w, sig)[2])
    chis = np.array(chis)
    imin = int(np.argmin(chis))
    target = chis[imin] + 1.0
    below = np.where(chis <= target)[0]
    loF, hiF = float(gridF[below.min()]), float(gridF[below.max()])

    # Competing explanations
    inner_freq = None
    eb_path = D / f"{tic}_vari_eclipsing_binary.csv"
    if eb_path.exists():
        inner_freq = float(pd.read_csv(eb_path).iloc[0].frequency)
    tem = []
    if inner_freq:
        for e_in in [0.0, 0.05, 0.2]:
            Xi = ga.orbit_design(t, psi, 1.0 / inner_freq, e=e_in, tp=0)
            _, _, ch = ga.fit_linear(np.column_stack([X0, Xi]), w, sig)
            tem.append(dict(inner_e=e_in, chi2=float(ch)))
    vim = []
    for Fc in [10000.0, 30000.0, 60000.0, 100000.0]:
        a = Fc / F - 1.0
        X = np.column_stack([X0, np.sin(np.radians(psi)) * a,
                             np.cos(np.radians(psi)) * a])
        _, _, ch = ga.fit_linear(X, w, sig)
        vim.append(dict(Fcms=Fc, chi2=float(ch)))
    # A run of full-orbit and uv-plane diagnostics
    out = dict(
        tic=tic, sid=sid, n=len(t), n_skipped=len(skipped),
        tmin=float(t.min()), tmax=float(t.max()),
        chi2_null=float(chi0), dof_null=len(t) - X0.shape[1],
        null_rms_mas=float(np.sqrt(np.mean(r0 * r0))),
        sig_median=float(np.median(sig)),
        Pcat=Pcat, ecat=ecat, tpcat_BTJD=tpcat, incl_nss=incl,
        deproj=deproj, flux_factor_cms_vim=float(nss.flux_factor_cms_vim),
        flux_factor_err=float(nss.flux_factor_cms_vim_error),
        nss_significance=float(nss.significance),
        fixed_p=Pcat, fixed_e=ecat, fixed_chi_const=fixed["chi_const"],
        fixed_ampTI_const=fixed["ampTI_const"], fixed_Fcms=fixed["Fcms"],
        fixed_chi_bright=fixed["chi_bright"],
        fixed_ampTI_bright=fixed["ampTI_bright"],
        fixed_a_var_mas=fixed["ampTI_bright"] / deproj,
        catalog_a_var_mas=float(nss.semi_major_axis),
        catalog_a_var_err=float(nss.semi_major_axis_error),
        fixed_Fcms_CI_1sigma=[loF, hiF],
        free_P=float(Pfit), free_e=float(efit), free_tp_BTJD=float(tpfit),
        free_Fcms=float(Fcfit), free_chi2=float(chif), free_ampTI=ampTI,
        free_a_var_mas=float(a_var),
        free_rms_mas=float(np.sqrt(np.mean(rf * rf))),
        inner_orbit_tests=tem, vim_only_tests=vim,
    )
    return out


if __name__ == "__main__":
    allout = {}
    for tic, sid in SIDS.items():
        out = analyse(tic, sid)
        allout[tic] = out
        print("=== ", tic, flush=True)
        print(json.dumps(out, indent=1, default=lambda o: None), flush=True)
    (TEAM / "two_dim_astrometry_summary.json").write_text(
        json.dumps(allout, indent=1), encoding="utf-8")
