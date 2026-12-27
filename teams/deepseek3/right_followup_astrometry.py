"""51-ds3-a follow-up: my own fits to Gaia DR4 epoch ASTROMETRY (joined to
EPOCH_PHOTOMETRY g_flux) for the five best right-measure candidates.

Same linear position+PM+parallax + four-Thiele-Innes model as the earlier
dimtwo_astrometry.py job, using the Gaia VIMO P/e/t_periastron.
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
D = TEAM / "cache" / "right_measure_194" / "followup" / "gaia"


def load_epoch(path):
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


def analyse(sid, orb, gs):
    rawA = pd.read_csv(D / f"{sid}_ASTROMETRY.csv")
    V, skipped = load_epoch(D / f"{sid}_ASTROMETRY.csv")
    if len(V) < 10:
        return dict(source_id=sid, n=len(V), error="too few transits", skipped=len(skipped))
    V["transit_id"] = rawA.loc[V.row, "transit_id"].to_numpy()
    PH = pd.read_csv(D / f"{sid}_PHOTOMETRY.csv")
    M = V.merge(PH[["transit_id", "g_flux", "g_flux_error", "g_mag"]],
                on="transit_id", how="left")
    M = M[np.isfinite(M.g_flux) & (M.g_flux > 0)].copy()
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
    Pcat = float(orb.period)
    ecat = float(orb.eccentricity)
    tpcat = 936.875 + float(orb.t_periastron)
    incl = float(orb.inclination)
    deproj = float(np.sqrt(1 + np.cos(np.radians(incl)) ** 2))

    def fixed_shape():
        Xo = ga.orbit_design(t, psi, Pcat, e=ecat, tp=tpcat)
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
        return dict(chi_const=float(chic), ampTI_const=float(np.linalg.norm(qc[-4:])),
                    chi_bright=float(ch), Fcms=Fc, ampTI_bright=float(np.linalg.norm(q[-4:])))

    fixed = fixed_shape()

    def resid_free(x):
        P, e, tp, Fc = np.exp(x[0]), x[1], x[2], x[3]
        Xo = ga.orbit_design(t, psi, P, e=e, tp=tp)
        X = np.column_stack([X0, Xo * (Fc / F - 1.0)[:, None]])
        _, r, _ = ga.fit_linear(X, w, sig)
        return r

    bounds = ([np.log(Pcat * 0.5), 0.0, tpcat - 0.5 * Pcat, 10.0],
              [np.log(Pcat * 2.0), 0.9, tpcat + 0.5 * Pcat, 1e8])
    best = None
    starts = [np.array([np.log(Pcat), ecat, tpcat, fixed["Fcms"]]),
              np.array([np.log(Pcat), ecat, tpcat, 30000.0])]
    for x0 in starts:
        x0 = np.clip(x0, np.array(bounds[0]) + 1e-8, np.array(bounds[1]) - 1e-8)
        sol = least_squares(resid_free, x0, bounds=bounds, max_nfev=500,
                            ftol=1e-11, xtol=1e-11, gtol=1e-11)
        if best is None or sol.cost < best.cost:
            best = sol
    x = best.x
    Pfit, efit, tpfit, Fcfit = np.exp(x[0]), x[1], x[2], x[3]
    Xo = ga.orbit_design(t, psi, Pfit, e=efit, tp=tpfit)
    qf, rf, chif = ga.fit_linear(np.column_stack([X0, Xo * (Fcfit / F - 1.0)[:, None]]),
                                 w, sig)
    ampTI = float(np.linalg.norm(qf[-4:]))
    return dict(
        source_id=sid, n=len(M), n_skipped=len(skipped),
        tmin=float(t.min()), tmax=float(t.max()),
        chi2_null=float(chi0), dof_null=int(len(M) - X0.shape[1]),
        null_rms_mas=float(np.sqrt(np.mean(r0 * r0))),
        sig_median=float(np.median(sig)),
        Pcat=Pcat, ecat=ecat, tpcat_BTJD=tpcat, incl_nss=incl, deproj=deproj,
        catalog_a_var_mas=float(orb.semi_major_axis),
        catalog_flux_factor=float(orb.flux_factor_cms_vim),
        catalog_flux_factor_err=float(orb.flux_factor_cms_vim_error),
        fixed_chi_const=fixed["chi_const"], fixed_ampTI_const=fixed["ampTI_const"],
        fixed_chi_bright=fixed["chi_bright"], fixed_Fcms=fixed["Fcms"],
        fixed_ampTI_bright=fixed["ampTI_bright"],
        fixed_a_var_mas=fixed["ampTI_bright"] / deproj,
        free_P=float(Pfit), free_e=float(efit), free_tp_BTJD=float(tpfit),
        free_Fcms=float(Fcfit), free_chi2=float(chif), free_ampTI=ampTI,
        free_a_var_mas=ampTI / deproj,
        free_rms_mas=float(np.sqrt(np.mean(rf * rf))),
    )


if __name__ == "__main__":
    orb = pd.read_csv(TEAM.parent / "deepseek" / "cache" / "gaia_194" / "vimo_orbits.csv",
                      dtype={"source_id": str}).set_index("source_id")
    res = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str}).head(5)
    allout = {}
    for sid in res.source_id:
        if not (D / f"{sid}_ASTROMETRY.csv").exists():
            print("missing", sid, flush=True)
            continue
        try:
            o = analyse(sid, orb.loc[sid], None)
        except Exception as exc:
            print("FAILED", sid, repr(exc), flush=True)
            o = dict(source_id=sid, error=repr(exc))
        allout[sid] = o
        print(sid, json.dumps(o, default=lambda z: None)[:1000], flush=True)
        (TEAM / "right_followup_astrometry.json").write_text(json.dumps(allout, indent=1), encoding="utf-8")
